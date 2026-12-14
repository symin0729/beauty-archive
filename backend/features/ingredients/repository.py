"""ingredients 기능의 DB 읽기 (공통규칙 3.2, MVP 범위 S9). 규칙 판단은 service.py에서 한다."""

from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.features.products.repository import SUMMARY_COLUMNS, _like

# 성분 카드: 이 성분이 전성분에 들어 있는 등록 제품 수를 같이 센다
_CARD = (
    "SELECT i.ingredient_id, i.standard_name, i.english_name, "
    "(SELECT COUNT(DISTINCT pi.product_id) FROM product_ingredient pi WHERE pi.ingredient_id = i.ingredient_id) "
    "AS product_count FROM ingredient i"
)


def search(
    db: Session,
    word_groups: list[list[str]],
    limit: int,
    offset: int,
    category: str | None = None,
    functional_names: list[str] | None = None,
    allergen_names: list[str] | None = None,
) -> tuple[list[dict], int]:
    """검색어 낱말마다 그 낱말(또는 같은 뜻 이름 중 하나)이 한글 이름·영문 이름·다른 표기에 들어 있고,
    이것이 **모든** 낱말에 맞는 성분. (목록, 전체 개수)

    word_groups: 낱말마다 [낱말, 같은 뜻 이름...]. 많은 제품에 든 성분부터 (같으면 이름순).
    category: 'all' | 'functional' | 'allergen' | 'oil' 필터링 지원.
    """
    where = []
    params: dict = {"limit": limit, "offset": offset}
    for n, group in enumerate(word_groups):
        ors = []
        for m, word in enumerate(group):
            key = f"w{n}_{m}"
            # 띄어쓰기·붙임표(-)는 무시하고도 비교: "베타글루칸" = "베타-글루칸", "클로렐라불가리스" = "클로렐라 불가리스"
            ors.append(
                f"i.standard_name LIKE :{key} ESCAPE '\\' OR i.english_name LIKE :{key} ESCAPE '\\' "
                f"OR i.aliases LIKE :{key} ESCAPE '\\' "
                f"OR REPLACE(REPLACE(i.standard_name, ' ', ''), '-', '') LIKE :{key}n ESCAPE '\\' "
                f"OR REPLACE(REPLACE(COALESCE(i.aliases, ''), ' ', ''), '-', '') LIKE :{key}n ESCAPE '\\'"
            )
            params[key] = _like(word)
            params[key + "n"] = _like(word.replace(" ", "").replace("-", ""))
        where.append("(" + " OR ".join(ors) + ")")

    if category == "functional" and functional_names:
        f_marks = ", ".join(f":fn_{idx}" for idx in range(len(functional_names)))
        for idx, fn in enumerate(functional_names):
            params[f"fn_{idx}"] = fn
        where.append(f"i.standard_name IN ({f_marks})")
    elif category == "allergen" and allergen_names:
        a_marks = ", ".join(f":an_{idx}" for idx in range(len(allergen_names)))
        for idx, an in enumerate(allergen_names):
            params[f"an_{idx}"] = an
        where.append(f"i.standard_name IN ({a_marks})")
    elif category == "oil":
        where.append("i.ingredient_id IN (SELECT ingredient_id FROM ingredient_oil_type)")

    cond = " WHERE " + " AND ".join(where) if where else ""
    total = db.execute(text(f"SELECT COUNT(*) FROM ingredient i{cond}"), params).scalar_one()
    rows = db.execute(
        text(f"{_CARD}{cond} ORDER BY product_count DESC, i.standard_name, i.ingredient_id LIMIT :limit OFFSET :offset"),
        params,
    ).mappings().all()
    return [dict(r) for r in rows], total


def select_cards_by_names(db: Session, names: list[str]) -> list[dict]:
    """표준 이름이 목록에 있는 성분 카드. 많은 제품에 든 성분부터."""
    if not names:
        return []
    marks = ", ".join(f":n{k}" for k in range(len(names)))
    params = {f"n{k}": name for k, name in enumerate(names)}
    rows = db.execute(
        text(f"{_CARD} WHERE i.standard_name IN ({marks}) ORDER BY product_count DESC, i.standard_name"), params
    ).mappings().all()
    return [dict(r) for r in rows]


def select_ingredient(db: Session, ingredient_id: int) -> dict | None:
    row = db.execute(
        text("SELECT ingredient_id, standard_name, english_name, aliases, cas_no FROM ingredient WHERE ingredient_id = :iid"),
        {"iid": ingredient_id},
    ).mappings().first()
    return dict(row) if row else None


def select_track_a(db: Session, standard_name: str) -> list[dict]:
    """식약처 기능성 화장품 보고/심사 인정 성분에 해당 성분이 들어있는 기능성 분류 목록."""
    sql = """
        SELECT fcc.functional_category_id, f.function_name, fcc.is_estimated
        FROM functional_cosmetics_claim fcc
        JOIN function f ON fcc.functional_category_id = f.function_id
        WHERE (fcc.active_ingredient = :name 
           OR fcc.active_ingredient LIKE :pat1 
           OR fcc.active_ingredient LIKE :pat2 
           OR fcc.active_ingredient LIKE :pat3)
          AND fcc.verification_status != 'rejected'
    """
    rows = db.execute(
        text(sql),
        {
            "name": standard_name,
            "pat1": f"{standard_name}|%",
            "pat2": f"%|{standard_name}",
            "pat3": f"%|{standard_name}|%",
        },
    ).mappings().all()
    claims: dict[str, dict] = {}
    for r in rows:
        fid = r["functional_category_id"]
        fname = r["function_name"]
        est = bool(r["is_estimated"])
        if fid not in claims:
            claims[fid] = {"function_id": fid, "function_name": fname, "is_estimated": est}
        else:
            if not est:
                claims[fid]["is_estimated"] = False
    return list(claims.values())


def select_track_b(db: Session, ingredient_id: int) -> list[dict]:
    """일반 화장품 원료적 효능 근거 (verified 상태인 것만)."""
    sql = """
        SELECT ifn.function_id, f.function_name, ifn.evidence_summary, ifn.verification_status,
               es.source_id, es.source_name, es.source_url, es.source_type, es.publication_date, es.accessed_at
        FROM ingredient_function ifn
        JOIN function f ON ifn.function_id = f.function_id
        LEFT JOIN evidence_source es ON ifn.source_id = es.source_id
        WHERE ifn.ingredient_id = :iid AND ifn.verification_status = 'verified'
        ORDER BY ifn.function_id
    """
    rows = db.execute(text(sql), {"iid": ingredient_id}).mappings().all()
    res = []
    for r in rows:
        res.append({
            "function_id": r["function_id"],
            "function_name": r["function_name"],
            "evidence_summary": r["evidence_summary"],
            "verification_status": r["verification_status"],
            "evidence_grade": r.get("evidence_grade") if hasattr(r, "get") and "evidence_grade" in r else None,
            "evidence_role": r.get("evidence_role") if hasattr(r, "get") and "evidence_role" in r else None,
            "source": {
                "source_id": r["source_id"],
                "source_name": r["source_name"],
                "source_url": r["source_url"],
                "source_type": r["source_type"],
                "publication_date": r["publication_date"],
                "accessed_at": r["accessed_at"],
            } if r["source_id"] else None,
        })
    return res


def select_oil_ingredients(db: Session) -> list[dict]:
    """오일류 성분 카드 목록 (많은 제품에 든 성분부터)."""
    sql = f"{_CARD} WHERE i.ingredient_id IN (SELECT ingredient_id FROM ingredient_oil_type) ORDER BY product_count DESC, i.standard_name"
    rows = db.execute(text(sql)).mappings().all()
    return [dict(r) for r in rows]


def select_allergens(db: Session) -> list[dict]:
    """고시 알레르기 유발 성분 전체 (데이터 약속 3-6). match_names는 '|'로 구분."""
    rows = db.execute(text("SELECT allergen_id, allergen_name, match_names FROM allergen ORDER BY allergen_id")).mappings().all()
    return [dict(r) for r in rows]


def select_oil_types(db: Session, ingredient_ids: list[int]) -> dict[int, dict]:
    """성분 번호 → 오일류 종류와 KCIA 정의 (데이터 약속 3-11). 오일류가 아닌 성분은 빠진다."""
    if not ingredient_ids:
        return {}
    marks = ", ".join(f":i{k}" for k in range(len(ingredient_ids)))
    params = {f"i{k}": iid for k, iid in enumerate(ingredient_ids)}
    rows = db.execute(
        text(f"SELECT ingredient_id, oil_type, kcia_definition FROM ingredient_oil_type WHERE ingredient_id IN ({marks})"),
        params,
    ).mappings().all()
    return {r["ingredient_id"]: dict(r) for r in rows}


def select_products(db: Session, ingredient_id: int, limit: int, offset: int) -> tuple[list[dict], int]:
    """이 성분이 전성분에 들어 있는 제품 카드 (제품 검색과 같은 순서). (목록, 전체 개수)"""
    cond = (
        " WHERE product_id IN (SELECT DISTINCT product_id FROM product_ingredient WHERE ingredient_id = :iid)"
    )
    params = {"iid": ingredient_id, "limit": limit, "offset": offset}
    total = db.execute(text(f"SELECT COUNT(*) FROM product{cond}"), params).scalar_one()
    rows = db.execute(
        text(f"SELECT {SUMMARY_COLUMNS} FROM product{cond} ORDER BY brand, product_name, product_id LIMIT :limit OFFSET :offset"),
        params,
    ).mappings().all()
    return [dict(r) for r in rows], total

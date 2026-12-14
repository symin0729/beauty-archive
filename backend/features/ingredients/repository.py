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


def search(db: Session, word_groups: list[list[str]], limit: int, offset: int) -> tuple[list[dict], int]:
    """검색어 낱말마다 그 낱말(또는 같은 뜻 이름 중 하나)이 한글 이름·영문 이름·다른 표기에 들어 있고,
    이것이 **모든** 낱말에 맞는 성분. (목록, 전체 개수)

    word_groups: 낱말마다 [낱말, 같은 뜻 이름...]. 많은 제품에 든 성분부터 (같으면 이름순).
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
        text("SELECT ingredient_id, standard_name, english_name, aliases FROM ingredient WHERE ingredient_id = :iid"),
        {"iid": ingredient_id},
    ).mappings().first()
    return dict(row) if row else None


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

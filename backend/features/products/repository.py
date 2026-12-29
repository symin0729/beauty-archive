"""products 기능의 DB 읽기 (공통규칙 3.2). 규칙 판단은 service.py에서 한다."""

from datetime import datetime, timezone, timedelta
from sqlalchemy import text
from sqlalchemy.orm import Session

SUMMARY_COLUMNS = "product_id, product_name, clean_name, brand, category, volume, price, image_url, verification_status"

ROUTINE_STEP_ORDER_SQL = """
CASE category
  WHEN 'cleanser' THEN 1
  WHEN 'toner' THEN 2
  WHEN 'ampoule' THEN 3
  WHEN 'lotion/cream' THEN 4
  WHEN 'suncare' THEN 5
  ELSE 6
END
"""


def _like(word: str) -> str:
    """LIKE 검색어. %, _ 같은 특수 글자는 글자 그대로 찾도록 막는다."""
    return "%" + word.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def search(
    db: Session,
    words: list[str],
    brand: str | None,
    category: str | None,
    limit: int,
    offset: int,
    sort: str = "default",
    functional: str | None = None,
    allergen_free: bool = False,
) -> tuple[list[dict], int]:
    """검색어 낱말이 **모두** 제품명이나 브랜드에 들어 있는 제품. (목록, 전체 개수)"""
    params: dict = {"limit": limit, "offset": offset}
    where = []
    if words:
        full_q = " ".join(words).strip()
        full_q_ns = full_q.replace(" ", "")
        params["full_q"] = full_q
        params["full_q_ns"] = full_q_ns

        name_cond = []
        score_terms = []
        for i, word in enumerate(words):
            w_ns = word.replace(" ", "")
            cond_i = f"(LOWER(product_name) LIKE LOWER(:w{i}) ESCAPE '\\' OR LOWER(brand) LIKE LOWER(:w{i}) ESCAPE '\\' OR LOWER(clean_name) LIKE LOWER(:w{i}) ESCAPE '\\' OR REPLACE(LOWER(product_name), ' ', '') LIKE LOWER(:nsw{i}) ESCAPE '\\' OR REPLACE(LOWER(brand), ' ', '') LIKE LOWER(:nsw{i}) ESCAPE '\\' OR REPLACE(LOWER(clean_name), ' ', '') LIKE LOWER(:nsw{i}) ESCAPE '\\' OR REPLACE(LOWER(brand || clean_name), ' ', '') LIKE LOWER(:nsw{i}) ESCAPE '\\' OR REPLACE(LOWER(brand || product_name), ' ', '') LIKE LOWER(:nsw{i}) ESCAPE '\\')"
            name_cond.append(cond_i)
            score_terms.append(f"(CASE WHEN {cond_i} THEN 10 ELSE 0 END)")
            params[f"w{i}"] = _like(word)
            params[f"nsw{i}"] = _like(w_ns)

        all_words_sql = " AND ".join(name_cond)
        score_sql = " + ".join(score_terms)

        relevance_sql = f"""
        CASE
          WHEN LOWER(brand || ' ' || clean_name) = LOWER(:full_q) THEN 1000
          WHEN REPLACE(LOWER(brand || clean_name), ' ', '') = LOWER(:full_q_ns) THEN 1000
          WHEN LOWER(clean_name) = LOWER(:full_q) THEN 1000
          WHEN REPLACE(LOWER(clean_name), ' ', '') = LOWER(:full_q_ns) THEN 1000
          WHEN LOWER(product_name) = LOWER(:full_q) THEN 900
          WHEN REPLACE(LOWER(product_name), ' ', '') = LOWER(:full_q_ns) THEN 900
          WHEN REPLACE(LOWER(brand || product_name), ' ', '') = LOWER(:full_q_ns) THEN 900
          ELSE 500 + ({score_sql})
        END
        """
        where.append(f"({all_words_sql})")
        order_clause = f"({relevance_sql}) DESC, {ROUTINE_STEP_ORDER_SQL}, brand, clean_name, product_name, product_id"
    else:
        order_clause = f"{ROUTINE_STEP_ORDER_SQL}, brand, clean_name, product_name, product_id"

    if sort == "price_asc":
        order_clause = "CASE WHEN price IS NULL OR price <= 0 THEN 1 ELSE 0 END, price ASC, brand, clean_name, product_name, product_id"
    elif sort == "price_desc":
        order_clause = "CASE WHEN price IS NULL OR price <= 0 THEN 1 ELSE 0 END, price DESC, brand, clean_name, product_name, product_id"
    elif sort == "name_asc":
        order_clause = "COALESCE(clean_name, product_name) ASC, brand, product_id"

    if brand:
        where.append("brand = :brand")
        params["brand"] = brand
    if category:
        if category == "skincare":
            where.append("category IN ('toner', 'ampoule', 'lotion/cream')")
        else:
            where.append("category = :category")
            params["category"] = category
    if functional:
        where.append("product_id IN (SELECT product_id FROM functional_cosmetics_claim WHERE functional_category_id = :functional AND verification_status = 'verified')")
        params["functional"] = functional
    if allergen_free:
        where.append("product_id NOT IN (SELECT product_id FROM product_allergen)")

    cond = " WHERE " + " AND ".join(where) if where else ""
    total = db.execute(text(f"SELECT COUNT(*) FROM product{cond}"), params).scalar_one()
    rows = db.execute(
        text(f"SELECT {SUMMARY_COLUMNS} FROM product{cond} ORDER BY {order_clause} LIMIT :limit OFFSET :offset"),
        params,
    ).mappings().all()
    return [dict(r) for r in rows], total


def search_with_ingredients(
    db: Session,
    words: list[str],
    ingredient_ids: list[int],
    category: str | None,
    limit: int,
    offset: int,
    require_ingredient_match: bool = False,
    sort: str = "default",
    functional: str | None = None,
    allergen_free: bool = False,
) -> tuple[list[dict], int]:
    """홈 검색(explore): 낱말이 제품명·브랜드에 있거나, 성분 번호 중 하나가 전성분에 든 제품. (목록, 전체 개수)

    정확 일치 및 제품명 매칭이 우선, 그다음 연관 제품 및 성분 매칭 제품.
    require_ingredient_match: True이면 성분 칩을 직접 선택한 경우로서 해당 정규 성분이 반드시 포함된 제품만 조회.
    """
    params: dict = {"limit": limit, "offset": offset}
    if words:
        full_q = " ".join(words).strip()
        full_q_ns = full_q.replace(" ", "")
        brand_cand = words[0]
        params["full_q"] = full_q
        params["full_q_ns"] = full_q_ns
        params["brand_cand"] = brand_cand
        params["brand_cand_ns"] = brand_cand.replace(" ", "")

        name_cond = []
        score_terms = []
        for i, word in enumerate(words):
            w_ns = word.replace(" ", "")
            cond_i = f"(LOWER(product_name) LIKE LOWER(:w{i}) ESCAPE '\\' OR LOWER(brand) LIKE LOWER(:w{i}) ESCAPE '\\' OR LOWER(clean_name) LIKE LOWER(:w{i}) ESCAPE '\\' OR REPLACE(LOWER(product_name), ' ', '') LIKE LOWER(:nsw{i}) ESCAPE '\\' OR REPLACE(LOWER(brand), ' ', '') LIKE LOWER(:nsw{i}) ESCAPE '\\' OR REPLACE(LOWER(clean_name), ' ', '') LIKE LOWER(:nsw{i}) ESCAPE '\\' OR REPLACE(LOWER(brand || clean_name), ' ', '') LIKE LOWER(:nsw{i}) ESCAPE '\\' OR REPLACE(LOWER(brand || product_name), ' ', '') LIKE LOWER(:nsw{i}) ESCAPE '\\')"
            name_cond.append(cond_i)
            score_terms.append(f"(CASE WHEN {cond_i} THEN 10 ELSE 0 END)")
            params[f"w{i}"] = _like(word)
            params[f"nsw{i}"] = _like(w_ns)

        all_words_sql = " AND ".join(name_cond)
        any_words_sql = " OR ".join(name_cond)
        score_sql = " + ".join(score_terms)

        relevance_sql = f"""
        CASE
          WHEN LOWER(brand || ' ' || clean_name) = LOWER(:full_q) THEN 1000
          WHEN REPLACE(LOWER(brand || clean_name), ' ', '') = LOWER(:full_q_ns) THEN 1000
          WHEN LOWER(clean_name) = LOWER(:full_q) THEN 1000
          WHEN REPLACE(LOWER(clean_name), ' ', '') = LOWER(:full_q_ns) THEN 1000
          WHEN LOWER(product_name) = LOWER(:full_q) THEN 900
          WHEN REPLACE(LOWER(product_name), ' ', '') = LOWER(:full_q_ns) THEN 900
          WHEN REPLACE(LOWER(brand || product_name), ' ', '') = LOWER(:full_q_ns) THEN 900
          WHEN ({all_words_sql}) THEN 500 + ({score_sql})
          ELSE ({score_sql}) + (CASE WHEN LOWER(brand) = LOWER(:brand_cand) OR REPLACE(LOWER(brand), ' ', '') = LOWER(:brand_cand_ns) THEN 30 ELSE 0 END)
        END
        """
        name_sql = any_words_sql
        order_clause = f"({relevance_sql}) DESC, {ROUTINE_STEP_ORDER_SQL}, brand, clean_name, product_name, product_id"
        name_match_sql = f"CASE WHEN ({all_words_sql}) THEN 1 WHEN ({any_words_sql}) THEN 1 ELSE 0 END"
    else:
        name_sql = "FALSE"
        order_clause = f"{ROUTINE_STEP_ORDER_SQL}, brand, clean_name, product_name, product_id"
        name_match_sql = "0"

    if sort == "price_asc":
        order_clause = "CASE WHEN price IS NULL OR price <= 0 THEN 1 ELSE 0 END, price ASC, brand, clean_name, product_name, product_id"
    elif sort == "price_desc":
        order_clause = "CASE WHEN price IS NULL OR price <= 0 THEN 1 ELSE 0 END, price DESC, brand, clean_name, product_name, product_id"
    elif sort == "name_asc":
        order_clause = "COALESCE(clean_name, product_name) ASC, brand, product_id"

    if ingredient_ids:
        marks = ", ".join(f":g{k}" for k in range(len(ingredient_ids)))
        params.update({f"g{k}": gid for k, gid in enumerate(ingredient_ids)})
        ing_sql = f"product_id IN (SELECT product_id FROM product_ingredient WHERE ingredient_id IN ({marks}))"
    else:
        ing_sql = "FALSE"
    if require_ingredient_match:
        cond = ing_sql
    else:
        cond = f"(({name_sql}) OR {ing_sql})"
    if category:
        if category == "skincare":
            cond += " AND category IN ('toner', 'ampoule', 'lotion/cream')"
        else:
            cond += " AND category = :category"
            params["category"] = category
    if functional:
        cond += " AND product_id IN (SELECT product_id FROM functional_cosmetics_claim WHERE functional_category_id = :functional AND verification_status = 'verified')"
        params["functional"] = functional
    if allergen_free:
        cond += " AND product_id NOT IN (SELECT product_id FROM product_allergen)"
    total = db.execute(text(f"SELECT COUNT(*) FROM product WHERE {cond}"), params).scalar_one()
    rows = db.execute(
        text(
            f"SELECT {SUMMARY_COLUMNS}, {name_match_sql} AS name_match FROM product WHERE {cond} "
            f"ORDER BY {order_clause} LIMIT :limit OFFSET :offset"
        ),
        params,
    ).mappings().all()
    return [dict(r) for r in rows], total


def select_first_matched_ingredients(db: Session, product_ids: list[int], ingredient_ids: list[int]) -> dict[int, str]:
    """제품 번호 → 성분 번호 중 전성분에서 가장 앞에 나오는 성분의 표준 이름 (왜 결과에 나왔는지 표시용)."""
    if not product_ids or not ingredient_ids:
        return {}
    pm = ", ".join(f":p{k}" for k in range(len(product_ids)))
    gm = ", ".join(f":g{k}" for k in range(len(ingredient_ids)))
    params = {**{f"p{k}": v for k, v in enumerate(product_ids)}, **{f"g{k}": v for k, v in enumerate(ingredient_ids)}}
    rows = db.execute(text(
        f"SELECT pi.product_id, i.standard_name FROM product_ingredient pi JOIN ingredient i USING (ingredient_id) "
        f"WHERE pi.product_id IN ({pm}) AND pi.ingredient_id IN ({gm}) ORDER BY pi.product_id, pi.ingredient_order"
    ), params).all()
    found: dict[int, str] = {}
    for pid, name in rows:
        found.setdefault(pid, name)
    return found


def select_summaries(db: Session, product_ids: list[int]) -> dict[int, dict]:
    """번호 → 제품 카드 정보. 없는 번호는 빠진다."""
    if not product_ids:
        return {}
    marks = ", ".join(f":p{i}" for i in range(len(product_ids)))
    params = {f"p{i}": pid for i, pid in enumerate(product_ids)}
    rows = db.execute(
        text(f"SELECT {SUMMARY_COLUMNS} FROM product WHERE product_id IN ({marks})"), params
    ).mappings().all()
    return {r["product_id"]: dict(r) for r in rows}


SELECT_PRODUCT_SQL = (
    'SELECT product_id, product_name, clean_name, brand, category, volume, price, image_url, '
    'verification_status, ingredients_raw, functional_check_status, functional_checked_at, '
    'source_id, product_version FROM product WHERE product_id = :pid'
)

SELECT_INGREDIENTS_SQL = (
    'SELECT pi.ingredient_order, pi.raw_ingredient_name, pi.ingredient_id, i.standard_name, '
    'pi.mapping_status FROM product_ingredient pi LEFT JOIN ingredient i ON i.ingredient_id = '
    'pi.ingredient_id WHERE pi.product_id = :pid ORDER BY pi.ingredient_order'
)

SELECT_FUNCTIONAL_CLAIMS_SQL = (
    'SELECT c.functional_category_id AS function_id, f.function_name, c.active_ingredient, '
    'c.is_estimated, c.source_id, c.mfds_report_no, c.spf, c.pa FROM functional_cosmetics_claim c '
    'JOIN function f ON f.function_id = c.functional_category_id WHERE c.product_id = :pid ORDER BY '
    'c.functional_category_id'
)

SELECT_ALLERGENS_SQL = (
    'SELECT pa.allergen_id, a.allergen_name, pa.raw_ingredient_name FROM product_allergen pa JOIN '
    'allergen a ON a.allergen_id = pa.allergen_id WHERE pa.product_id = :pid ORDER BY pa.allergen_id'
)

SELECT_OIL_INGREDIENTS_SQL = (
    'SELECT po.oil_type, po.raw_ingredient_name, MIN(pi.ingredient_order) AS first_order FROM '
    'product_oil_ingredient po LEFT JOIN product_ingredient pi ON pi.product_id = po.product_id AND '
    'pi.ingredient_id = po.ingredient_id WHERE po.product_id = :pid GROUP BY po.oil_type, '
    'po.ingredient_id, po.raw_ingredient_name ORDER BY first_order, po.ingredient_id'
)

SELECT_GENERAL_TAGS_SQL = (
    'SELECT pg.function_id, f.function_name, pg.raw_ingredient_name, inf.evidence_summary, '
    'MIN(pi.ingredient_order) AS first_order FROM product_general_tag pg JOIN ingredient_function '
    'inf ON inf.ingredient_id = pg.ingredient_id AND inf.function_id = pg.function_id JOIN function '
    'f ON f.function_id = pg.function_id LEFT JOIN product_ingredient pi ON pi.product_id = '
    'pg.product_id AND pi.ingredient_id = pg.ingredient_id WHERE pg.product_id = :pid AND '
    "inf.verification_status = 'verified' GROUP BY pg.function_id, f.function_name, "
    'pg.ingredient_id, pg.raw_ingredient_name, inf.evidence_summary ORDER BY pg.function_id, '
    'first_order, pg.ingredient_id'
)

SELECT_SOURCE_SQL = (
    'SELECT source_url, accessed_at FROM evidence_source WHERE source_id = :sid'
)


def select_product(db: Session, product_id: int) -> dict | None:
    row = db.execute(
        text(
            SELECT_PRODUCT_SQL
        ),
        {"pid": product_id},
    ).mappings().first()
    return dict(row) if row else None


def select_ingredients(db: Session, product_id: int) -> list[dict]:
    """제품-성분 연결, 전성분 원문 순서대로."""
    rows = db.execute(
        text(
            SELECT_INGREDIENTS_SQL
        ),
        {"pid": product_id},
    ).mappings().all()
    return [dict(r) for r in rows]


def select_active_ingredient_texts(db: Session) -> list[str]:
    """모든 제품의 기능성 주성분 칸(active_ingredient, `|` 구분) 값. 검증 완료(verified)된 줄만 조회한다."""
    return list(db.execute(text(
        "SELECT DISTINCT active_ingredient FROM functional_cosmetics_claim "
        "WHERE COALESCE(active_ingredient, '') <> '' AND verification_status = 'verified'"
    )).scalars().all())


def select_ingredient_names(db: Session) -> list[dict]:
    """성분 사전의 표준 이름과 다른 표기 (기능성 주성분 이름 맞추기용)."""
    rows = db.execute(text("SELECT standard_name, aliases FROM ingredient")).mappings().all()
    return [dict(r) for r in rows]


def select_functional_claims(db: Session, product_id: int) -> list[dict]:
    rows = db.execute(
        text(
            SELECT_FUNCTIONAL_CLAIMS_SQL
        ),
        {"pid": product_id},
    ).mappings().all()
    return [dict(r) for r in rows]


def select_allergens(db: Session, product_id: int) -> list[dict]:
    rows = db.execute(
        text(
            SELECT_ALLERGENS_SQL
        ),
        {"pid": product_id},
    ).mappings().all()
    return [dict(r) for r in rows]


def select_oil_ingredients(db: Session, product_id: int) -> list[dict]:
    """제품별 오일류 성분 (데이터 약속 v0.10 3-12), 전성분 원문 순서대로 (같은 성분은 처음 나온 자리)."""
    rows = db.execute(
        text(
            SELECT_OIL_INGREDIENTS_SQL
        ),
        {"pid": product_id},
    ).mappings().all()
    return [dict(r) for r in rows]


def select_general_tags(db: Session, product_id: int) -> list[dict]:
    """제품별 태그 B (데이터 약속 3-9·3-10). **검토 끝난(`verified`) 성분-태그만**, 태그 번호 → 전성분 원문 순서.

    v3.4: 성분-태그마다 문헌 근거 요약(`evidence_summary`)도 함께.
    """
    rows = db.execute(
        text(
            SELECT_GENERAL_TAGS_SQL
        ),
        {"pid": product_id},
    ).mappings().all()
    return [dict(r) for r in rows]


def select_source(db: Session, source_id: int | None) -> dict | None:
    if source_id is None:
        return None
    row = db.execute(
        text(SELECT_SOURCE_SQL), {"sid": source_id}
    ).mappings().first()
    return dict(row) if row else None


def create_registration_request(
    db: Session,
    user_id: int,
    brand: str,
    product_name: str,
    category: str,
    product_url: str | None,
    comment: str | None,
    created_at: str,
) -> int:
    """제품 등록 요청을 저장하고 request_id를 반환한다."""
    result = db.execute(
        text(
            "INSERT INTO product_registration_request "
            "(user_id, brand, product_name, category, product_url, comment, status, created_at) "
            "VALUES (:user_id, :brand, :product_name, :category, :product_url, :comment, 'pending', :created_at)"
        ),
        {
            "user_id": user_id,
            "brand": brand,
            "product_name": product_name,
            "category": category,
            "product_url": product_url,
            "comment": comment,
            "created_at": created_at,
        },
    )
    db.commit()
    if hasattr(result, "lastrowid") and result.lastrowid is not None:
        return result.lastrowid
    row = db.execute(
        text(
            "SELECT request_id FROM product_registration_request WHERE user_id = :user_id ORDER BY request_id DESC LIMIT 1"
        ),
        {"user_id": user_id},
    ).first()
    return row[0] if row else 0


def get_registration_request(db: Session, request_id: int, user_id: int | None = None) -> dict | None:
    """request_id로 등록 요청 단건을 조회한다."""
    if user_id is not None:
        row = db.execute(
            text(
                "SELECT request_id, user_id, brand, product_name, category, product_url, comment, status, created_at "
                "FROM product_registration_request WHERE request_id = :req_id AND user_id = :user_id"
            ),
            {"req_id": request_id, "user_id": user_id},
        ).mappings().first()
    else:
        row = db.execute(
            text(
                "SELECT request_id, user_id, brand, product_name, category, product_url, comment, status, created_at "
                "FROM product_registration_request WHERE request_id = :req_id"
            ),
            {"req_id": request_id},
        ).mappings().first()
    return dict(row) if row else None


def select_facts_many(db: Session, product_ids: list[int]) -> dict[int, dict]:
    """단건과 같은 조건으로 제품 정보를 묶어 읽어요."""
    ids = list(dict.fromkeys(product_ids))
    if not ids:
        return {}
    marks = ", ".join(f":p{i}" for i in range(len(ids)))
    params = {f"p{i}": pid for i, pid in enumerate(ids)}
    rows = db.execute(text(SELECT_PRODUCT_SQL.replace("product_id = :pid", f"product_id IN ({marks})")), params).mappings().all()
    found = {r["product_id"]: {"product": dict(r)} for r in rows}
    specs = (
        ("ingredients", SELECT_INGREDIENTS_SQL, "pi"),
        ("claims", SELECT_FUNCTIONAL_CLAIMS_SQL, "c"),
        ("allergens", SELECT_ALLERGENS_SQL, "pa"),
        ("oils", SELECT_OIL_INGREDIENTS_SQL, "po"),
        ("general", SELECT_GENERAL_TAGS_SQL, "pg"),
    )
    for key, sql, alias in specs:
        for data in found.values():
            data[key] = []
        sql = sql.replace("SELECT ", f"SELECT {alias}.product_id AS batch_product_id, ", 1)
        sql = sql.replace(f"{alias}.product_id = :pid", f"{alias}.product_id IN ({marks})")
        if "GROUP BY " in sql:
            sql = sql.replace("GROUP BY ", f"GROUP BY {alias}.product_id, ", 1)
        for row in db.execute(text(sql), params).mappings():
            item = dict(row)
            pid = item.pop("batch_product_id")
            if pid in found:
                found[pid][key].append(item)
    source_ids = list({data["product"]["source_id"] for data in found.values()} - {None})
    sources = {}
    if source_ids:
        source_marks = ", ".join(f":s{i}" for i in range(len(source_ids)))
        sql = f"SELECT source_id, source_url, accessed_at FROM evidence_source WHERE source_id IN ({source_marks})"
        sources = {r["source_id"]: dict(r) for r in db.execute(text(sql), {f"s{i}": sid for i, sid in enumerate(source_ids)}).mappings()}
    for data in found.values():
        data["source"] = sources.get(data["product"]["source_id"])
    return found


def insert_usage_log(
    db: Session,
    *,
    user_id: int,
    product_id: int,
    rating: int,
    repurchase_intent: str,
    feel_tags_json: str,
    recorded_date: str,
    season: str,
    memo: str,
    now_str: str,
) -> int:
    """제품별 사용 기록을 등록하고 생성된 log_id를 반환합니다."""
    sql = """
    INSERT INTO product_usage_log (
        user_id, product_id, rating, repurchase_intent, feel_tags,
        recorded_date, season, memo, created_at, updated_at
    ) VALUES (
        :user_id, :product_id, :rating, :repurchase_intent, :feel_tags,
        :recorded_date, :season, :memo, :now_str, :now_str
    )
    """
    res = db.execute(
        text(sql),
        {
            "user_id": user_id,
            "product_id": product_id,
            "rating": rating,
            "repurchase_intent": repurchase_intent,
            "feel_tags": feel_tags_json,
            "recorded_date": recorded_date,
            "season": season,
            "memo": memo,
            "now_str": now_str,
        },
    )
    db.commit()
    # SQLite / Postgres 공통 또는 lastrowid 지원
    if hasattr(res, "lastrowid") and res.lastrowid:
        return res.lastrowid
    # fallback 조회
    row = db.execute(
        text("SELECT log_id FROM product_usage_log WHERE user_id = :uid AND product_id = :pid ORDER BY log_id DESC LIMIT 1"),
        {"uid": user_id, "pid": product_id},
    ).fetchone()
    return row[0] if row else 0


def find_usage_logs_by_user_and_product(db: Session, user_id: int, product_id: int) -> list[dict]:
    """해당 제품에 대해 사용자가 남긴 사용 기록들을 최신순으로 조회합니다."""
    sql = """
    SELECT
        log_id, user_id, product_id, rating, repurchase_intent,
        feel_tags, recorded_date, season, memo, created_at, updated_at
    FROM product_usage_log
    WHERE user_id = :user_id AND product_id = :product_id
    ORDER BY recorded_date DESC, log_id DESC
    """
    return [dict(r) for r in db.execute(text(sql), {"user_id": user_id, "product_id": product_id}).mappings()]


def find_usage_log_by_id(db: Session, log_id: int) -> dict | None:
    """log_id로 사용 기록 1건을 조회합니다."""
    sql = """
    SELECT
        log_id, user_id, product_id, rating, repurchase_intent,
        feel_tags, recorded_date, season, memo, created_at, updated_at
    FROM product_usage_log
    WHERE log_id = :log_id
    """
    row = db.execute(text(sql), {"log_id": log_id}).mappings().first()
    return dict(row) if row else None


def delete_usage_log(db: Session, log_id: int, user_id: int) -> bool:
    """사용자 본인의 사용 기록 1건을 삭제합니다."""
    sql = "DELETE FROM product_usage_log WHERE log_id = :log_id AND user_id = :user_id"
    res = db.execute(text(sql), {"log_id": log_id, "user_id": user_id})
    db.commit()
    return res.rowcount > 0


def update_usage_log(
    db: Session,
    *,
    log_id: int,
    user_id: int,
    product_id: int,
    rating: int,
    repurchase_intent: str,
    feel_tags_json: str,
    recorded_date: str,
    season: str,
    memo: str,
    now_str: str,
) -> bool:
    """v2 V3: 사용자의 기존 사용 기록 1건을 수정합니다."""
    sql = """
    UPDATE product_usage_log
    SET rating = :rating,
        repurchase_intent = :repurchase_intent,
        feel_tags = :feel_tags,
        recorded_date = :recorded_date,
        season = :season,
        memo = :memo,
        updated_at = :now_str
    WHERE log_id = :log_id AND user_id = :user_id AND product_id = :product_id
    """
    res = db.execute(
        text(sql),
        {
            "log_id": log_id,
            "user_id": user_id,
            "product_id": product_id,
            "rating": rating,
            "repurchase_intent": repurchase_intent,
            "feel_tags": feel_tags_json,
            "recorded_date": recorded_date,
            "season": season,
            "memo": memo,
            "now_str": now_str,
        },
    )
    db.commit()
    return res.rowcount > 0


def find_latest_usage_log_by_user_and_product(db: Session, user_id: int, product_id: int) -> dict | None:
    """v2 V4: 해당 제품에 대해 사용자가 남긴 가장 최근 사용 기록 1건을 조회합니다."""
    sql = """
    SELECT
        log_id, user_id, product_id, rating, repurchase_intent,
        feel_tags, recorded_date, season, memo, created_at, updated_at
    FROM product_usage_log
    WHERE user_id = :user_id AND product_id = :product_id
    ORDER BY recorded_date DESC, log_id DESC
    LIMIT 1
    """
    row = db.execute(text(sql), {"user_id": user_id, "product_id": product_id}).mappings().first()
    return dict(row) if row else None


def find_latest_usage_logs_for_products(db: Session, user_id: int, product_ids: list[int]) -> dict[int, dict]:
    """v2 V4: 여러 제품에 대해 사용자의 가장 최근 사용 기록을 조회하여 {product_id: log_dict}로 반환합니다."""
    if not product_ids:
        return {}
    placeholders = ", ".join(f":p{i}" for i in range(len(product_ids)))
    params = {f"p{i}": pid for i, pid in enumerate(product_ids)}
    params["user_id"] = user_id
    sql = f"""
    SELECT
        log_id, user_id, product_id, rating, repurchase_intent,
        feel_tags, recorded_date, season, memo, created_at, updated_at
    FROM product_usage_log
    WHERE user_id = :user_id AND product_id IN ({placeholders})
    ORDER BY recorded_date DESC, log_id DESC
    """
    rows = db.execute(text(sql), params).mappings().all()
    latest_map: dict[int, dict] = {}
    for r in rows:
        pid = r["product_id"]
        if pid not in latest_map:
            latest_map[pid] = dict(r)
    return latest_map


def find_recent_products_with_usage_logs(db: Session, user_id: int, limit: int = 8) -> list[dict]:
    """v2 V5: 사용자가 사용 기록을 남긴 최근 제품 목록을 최신 기록 순으로 반환합니다."""
    sql = """
    SELECT p.product_id, p.brand, COALESCE(p.clean_name, p.product_name) AS product_name,
           MAX(l.recorded_date) AS latest_recorded_date,
           MAX(l.log_id) AS latest_log_id
    FROM product_usage_log l
    JOIN product p ON p.product_id = l.product_id
    WHERE l.user_id = :user_id
    GROUP BY p.product_id, p.brand, COALESCE(p.clean_name, p.product_name)
    ORDER BY latest_recorded_date DESC, latest_log_id DESC
    LIMIT :limit
    """
    return [dict(r) for r in db.execute(text(sql), {"user_id": user_id, "limit": limit}).mappings()]


def find_usage_logs_by_user_and_date(db: Session, user_id: int, recorded_date: str) -> list[dict]:
    """v2: 특정 사용자가 특정 날짜(recorded_date)에 남긴 제품별 사용 기록 목록 (제품 기본정보 포함)"""
    sql = """
    SELECT l.log_id, l.user_id, l.product_id, l.rating, l.repurchase_intent,
           l.feel_tags, l.recorded_date, l.season, l.memo, l.created_at, l.updated_at,
           p.product_name, p.clean_name, p.brand, p.image_url
    FROM product_usage_log l
    JOIN product p ON l.product_id = p.product_id
    WHERE l.user_id = :user_id AND l.recorded_date = :recorded_date
    ORDER BY l.log_id ASC
    """
    rows = db.execute(text(sql), {"user_id": user_id, "recorded_date": recorded_date}).mappings().all()
    return [dict(r) for r in rows]


def find_usage_logs_by_user_and_dates(db: Session, user_id: int, dates: list[str]) -> list[dict]:
    """v2: 특정 사용자가 지정된 날짜들(dates)에 남긴 제품별 사용 기록 목록을 일괄 조회합니다 (N+1 방지)."""
    if not dates:
        return []
    unique_dates = list(set(dates))
    placeholders = ", ".join(f":d{i}" for i in range(len(unique_dates)))
    params = {f"d{i}": d for i, d in enumerate(unique_dates)}
    params["user_id"] = user_id
    sql = f"""
    SELECT l.log_id, l.user_id, l.product_id, l.rating, l.repurchase_intent,
           l.feel_tags, l.recorded_date, l.season, l.memo, l.created_at, l.updated_at,
           p.product_name, p.clean_name, p.brand, p.image_url
    FROM product_usage_log l
    JOIN product p ON l.product_id = p.product_id
    WHERE l.user_id = :user_id AND l.recorded_date IN ({placeholders})
    ORDER BY l.recorded_date DESC, l.log_id ASC
    """
    rows = db.execute(text(sql), params).mappings().all()
    return [dict(r) for r in rows]


def migrate_vanity_ratings_to_usage_logs(db: Session, user_id: int | None = None) -> int:
    """v2 D5: user_vanity_product에 기존 저장된 평점(rating) 및 메모(user_notes)를
    product_usage_log의 첫 번째 사용 기록으로 1회 안전하게 이관합니다.
    이미 product_usage_log에 기록이 존재하는 (user_id, product_id) 쌍은 건너뜁니다.
    이관된 행(row) 수를 반환합니다.
    """
    where_clause = "WHERE (v.rating IS NOT NULL OR (v.user_notes IS NOT NULL AND TRIM(v.user_notes) != ''))"
    params: dict = {}
    if user_id is not None:
        where_clause += " AND v.user_id = :user_id"
        params["user_id"] = user_id

    # 이미 기록이 있는 제품은 제외
    sql = f"""
    SELECT v.user_id, v.product_id, v.rating, v.user_notes, v.season,
           v.opened_at, v.added_at
    FROM user_vanity_product v
    {where_clause}
      AND NOT EXISTS (
          SELECT 1 FROM product_usage_log l
          WHERE l.user_id = v.user_id AND l.product_id = v.product_id
      )
    ORDER BY v.added_at ASC
    """
    rows = db.execute(text(sql), params).mappings().all()
    if not rows:
        return 0

    now_iso = datetime.now(timezone(timedelta(hours=9))).isoformat()
    today_str = now_iso[:10]

    migrated_count = 0
    insert_sql = """
    INSERT INTO product_usage_log (
        user_id, product_id, rating, repurchase_intent, feel_tags,
        recorded_date, season, memo, created_at, updated_at
    ) VALUES (
        :user_id, :product_id, :rating, :repurchase_intent, '[]',
        :recorded_date, :season, :memo, :created_at, :updated_at
    )
    """

    for r in rows:
        uid = r["user_id"]
        pid = r["product_id"]
        rating = r["rating"]
        notes = r["user_notes"] or ""
        season = r["season"]

        # 재구매 의사 추정: 별점 기반 (4~5: yes, 3: maybe, 1~2: no)
        repurchase = None
        if rating is not None:
            if rating >= 4:
                repurchase = "yes"
            elif rating == 3:
                repurchase = "maybe"
            elif rating in (1, 2):
                repurchase = "no"

        # 기록일 결정: opened_at -> added_at[:10] -> today
        rec_date = today_str
        if r["opened_at"] and len(r["opened_at"]) >= 10:
            rec_date = r["opened_at"][:10]
        elif r["added_at"] and len(r["added_at"]) >= 10:
            rec_date = r["added_at"][:10]

        # 계절 결정
        if not season:
            try:
                m = int(rec_date[5:7])
                if m in (3, 4, 5):
                    season = "spring"
                elif m in (6, 7, 8):
                    season = "summer"
                elif m in (9, 10, 11):
                    season = "fall"
                else:
                    season = "winter"
            except Exception:
                season = "all"

        created_at = r["added_at"] if r["added_at"] else now_iso

        db.execute(text(insert_sql), {
            "user_id": uid,
            "product_id": pid,
            "rating": rating,
            "repurchase_intent": repurchase,
            "recorded_date": rec_date,
            "season": season,
            "memo": notes,
            "created_at": created_at,
            "updated_at": now_iso,
        })
        migrated_count += 1

    db.commit()
    return migrated_count


def find_alternatives(
    db: Session,
    base_product_id: int,
    category: str,
    limit: int,
    offset: int,
    functional: str | None = None,
    allergen_free: bool = False,
    fragrance_free: bool = False,
    min_price: int | None = None,
    max_price: int | None = None,
    sort: str = "default",
) -> tuple[list[dict], int]:
    """대체 상품(다른 제품 찾아보기) 탐색 (v2 D10).

    기준 제품(base_product_id)을 제외하고, 사용자가 선택한 조건(카테고리, 기능성, 알레르기/향료 배제, 가격대)에 맞는 제품을 반환한다.
    """
    params: dict = {
        "base_pid": base_product_id,
        "category": category,
        "limit": limit,
        "offset": offset,
    }
    where = ["product_id != :base_pid"]

    if category == "skincare":
        where.append("category IN ('toner', 'ampoule', 'lotion/cream')")
    else:
        where.append("category = :category")

    if functional:
        where.append(
            "product_id IN ("
            "SELECT product_id FROM functional_cosmetics_claim "
            "WHERE functional_category_id = :functional AND verification_status = 'verified')"
        )
        params["functional"] = functional

    if allergen_free:
        where.append("product_id NOT IN (SELECT product_id FROM product_allergen)")

    if fragrance_free:
        where.append(
            "product_id NOT IN ("
            "SELECT pi.product_id FROM product_ingredient pi "
            "JOIN ingredient i ON pi.ingredient_id = i.ingredient_id "
            "WHERE i.standard_name = '향료') "
            "AND product_id NOT IN ("
            "SELECT product_id FROM product_ingredient WHERE raw_ingredient_name = '향료') "
            "AND ingredients_raw IS NOT NULL"
        )

    if min_price is not None:
        where.append("price >= :min_price")
        params["min_price"] = min_price

    if max_price is not None:
        where.append("price <= :max_price")
        params["max_price"] = max_price

    if sort == "price_asc":
        order_clause = "CASE WHEN price IS NULL OR price <= 0 THEN 1 ELSE 0 END, price ASC, brand, clean_name, product_name, product_id"
    elif sort == "price_desc":
        order_clause = "CASE WHEN price IS NULL OR price <= 0 THEN 1 ELSE 0 END, price DESC, brand, clean_name, product_name, product_id"
    elif sort == "name_asc":
        order_clause = "COALESCE(clean_name, product_name) ASC, brand, product_id"
    else:
        order_clause = f"{ROUTINE_STEP_ORDER_SQL}, brand, clean_name, product_name, product_id"

    cond = " WHERE " + " AND ".join(where)
    total = db.execute(text(f"SELECT COUNT(*) FROM product{cond}"), params).scalar_one()
    rows = db.execute(
        text(f"SELECT {SUMMARY_COLUMNS} FROM product{cond} ORDER BY {order_clause} LIMIT :limit OFFSET :offset"),
        params,
    ).mappings().all()
    return [dict(r) for r in rows], total






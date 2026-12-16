"""분석·비교 결과의 저장과 본인 기록 조회."""

import json
from sqlalchemy import text
from sqlalchemy.orm import Session

# 테이블·열 이름은 이 내부 목록에서만 고른다.
TABLES = {"analysis": ("analysis_run", "analysis_id"), "comparison": ("comparison_run", "comparison_id")}


def save(db: Session, kind: str, user_id: int, result: dict) -> dict:
    table, id_key = TABLES[kind]
    ids = ([p["product"]["product_id"] for p in result["routine_report"]["products"]]
           if kind == "analysis" else [c["product"]["product_id"] for c in result["columns"]])
    values = {"user_id": user_id, "product_ids": json.dumps(ids), "result_json": "{}",
              "data_version": result["data_version"], "rule_version": result["rule_version"], "created_at": result["created_at"]}
    if kind == "analysis":
        replace = result.get("analysis_type") == "replace"
        report = result["replaced_report"] if replace else result["routine_report"]  # API 4-8: replace면 #2의 상태
        values.update(analysis_type="replace" if replace else "routine", routine_type=result["routine_type"],
                      result_status=report["result_status"])
        if replace:
            values.update(replaced_product_id=result["replacement"]["before_product"]["product_id"],
                          new_product_id=result["replacement"]["after_product"]["product_id"])
    else:
        values["base_product_id"] = result["base_product_id"]
    columns = ", ".join(values)
    params = ", ".join(":" + k for k in values)
    record_id = db.execute(text(f"INSERT INTO {table} ({columns}) VALUES ({params}) RETURNING {id_key}"), values).scalar_one()
    saved = {**result, id_key: record_id}
    db.execute(text(f"UPDATE {table} SET result_json = :body WHERE {id_key} = :id"),
               {"body": json.dumps(saved, ensure_ascii=False), "id": record_id})
    db.commit()
    return saved


def get(db: Session, kind: str, user_id: int, record_id: int) -> dict | None:
    if kind not in TABLES:
        return None
    table, id_key = TABLES[kind]
    body = db.execute(text(f"SELECT result_json FROM {table} WHERE {id_key} = :id AND user_id = :uid"),
                      {"id": record_id, "uid": user_id}).scalar_one_or_none()
    return json.loads(body) if body is not None else None


def list_by_user(db: Session, kind: str, user_id: int, limit: int = 50) -> list[dict]:
    if kind not in TABLES:
        return []
    table, id_key = TABLES[kind]
    if kind == "analysis":
        rows = db.execute(
            text(f"SELECT analysis_id AS id, created_at, analysis_type, routine_type, result_json FROM {table} WHERE user_id = :uid ORDER BY created_at DESC, {id_key} DESC LIMIT :limit"),
            {"uid": user_id, "limit": limit}
        ).mappings().all()
    else:
        rows = db.execute(
            text(f"SELECT comparison_id AS id, created_at, result_json FROM {table} WHERE user_id = :uid ORDER BY created_at DESC, {id_key} DESC LIMIT :limit"),
            {"uid": user_id, "limit": limit}
        ).mappings().all()
    return [dict(r) for r in rows]


def delete(db: Session, kind: str, user_id: int, record_id: int) -> bool:
    if kind not in TABLES:
        return False
    table, id_key = TABLES[kind]
    result = db.execute(
        text(f"DELETE FROM {table} WHERE {id_key} = :id AND user_id = :uid"),
        {"id": record_id, "uid": user_id}
    )
    db.commit()
    return result.rowcount > 0


def select_verified_claims(db: Session, product_ids: list[int]) -> set[tuple[int, str]]:
    """검토 끝난(`verified`) 기능성 줄의 (제품 번호, 기능 번호). 루틴 분석 기능성 중복에서만 쓴다 (J-4 B)."""
    if not product_ids:
        return set()
    marks = ", ".join(f":p{i}" for i in range(len(product_ids)))
    rows = db.execute(
        text(f"SELECT product_id, functional_category_id FROM functional_cosmetics_claim "
             f"WHERE verification_status = 'verified' AND product_id IN ({marks})"),
        {f"p{i}": pid for i, pid in enumerate(product_ids)},
    ).all()
    return {(r[0], r[1]) for r in rows}


def select_ingredient_tags(db: Session) -> dict[int, list[tuple[str, str]]]:
    """표준 성분 번호 → 그 성분이 주성분으로 적힌 기능성 태그 [(기능 번호, 이름)]. 식약처 기능성 데이터 기준.

    주성분 이름은 표준 이름이나 다른 표기와 띄어쓰기만 빼고 같으면 같은 성분으로 본다. 취소된(rejected) 줄은 뺀다.
    """
    by_name: dict[str, set[tuple[str, str]]] = {}
    for fid, fname, names in db.execute(text(
            "SELECT DISTINCT c.functional_category_id, f.function_name, c.active_ingredient "
            "FROM functional_cosmetics_claim c JOIN function f ON f.function_id = c.functional_category_id "
            "WHERE c.active_ingredient IS NOT NULL AND c.verification_status <> 'rejected'")):
        for name in names.split("|"):
            if name.strip():
                by_name.setdefault("".join(name.split()), set()).add((fid, fname))
    tags: dict[int, list[tuple[str, str]]] = {}
    for iid, standard, aliases in db.execute(text("SELECT ingredient_id, standard_name, aliases FROM ingredient")):
        found = set()
        for name in [standard, *(aliases or "").split("|")]:
            found |= by_name.get("".join(name.split()), set())
        if found:
            tags[iid] = sorted(found)
    return tags

"""도구 ③ compare_products — 두 제품 비교 (명세서 §4.3.3, §1.5 v1.4 결정).

- 숫자는 사이트 비교 화면과 같은 코드로 계산한다 (`products.get_product_facts_many`,
  `analysis.service.shared_ingredient_ids`). 챗봇 답과 비교 화면 숫자가 항상 같다.
- 사용자(회원·비회원 쿠키)가 있으면 사이트 비교 기록에도 저장한다 (`analysis.service.compare`).
- 범위: 두 제품 1:1만. 루틴 전체 비교(routine_ids)는 고도화(§1.6).
- B안(명세서 계산식) 숫자 `overlap_rate`는 facts에만 계산해 둔다. 문장에 쓸지는 A/B 결과로 정한다.
"""

from sqlalchemy.orm import Session

from backend.common.errors import AppError
from backend.features.analysis import service as analysis
from backend.features.products import service as products

SPEC = {
    "name": "compare_products",
    "description": "두 제품의 공통 성분·기능성 겹침·향료·알레르기 유발 성분 차이를 계산한다. 사이트 비교 로직을 그대로 호출한다.",
    "parameters": {
        "type": "object",
        "properties": {
            "a": {"type": "integer", "description": "첫 번째 제품(보고 있는 화면 제품)"},
            "b": {"type": "integer", "description": "두 번째 제품(사용자가 고른 화장대 제품)"},
        },
        "required": ["a", "b"],
    },
}


def _name(col: dict) -> str:
    p = col["product"]
    return f"{p['brand']} {p.get('clean_name') or p['product_name']}"


def _tags(col: dict) -> list[str]:
    return [t["function_name"] for t in col.get("functional_tags") or []]


def run(db: Session, user_id: int | None, a: int, b: int) -> dict:
    if not isinstance(a, int) or not isinstance(b, int) or a == b:
        return {"ok": False, "error_code": "INVALID_ARGUMENT"}
    try:
        if user_id is not None:
            saved = analysis.compare(db, user_id, a, [b])
            columns, comparison_id = saved["columns"], saved.get("comparison_id")
        else:
            columns, comparison_id = products.get_product_facts_many(db, [a, b]), None
    except AppError as e:
        if e.code == "PRODUCT_NOT_FOUND":
            return {"ok": False, "error_code": "PRODUCT_NOT_FOUND"}
        raise
    if any(not c["ingredients"] for c in columns):
        return {"ok": False, "error_code": "NO_INGREDIENTS",
                "products": [_name(c) for c in columns if not c["ingredients"]]}

    shared_ids = analysis.shared_ingredient_ids(columns)
    names = {}
    # 첫 제품의 전성분 순서대로 이름을 모아, 답변에 앞쪽 성분부터 보여 줘요 (팀 리뷰 22번)
    for c in columns:
        for i in sorted(c["ingredients"], key=lambda i: i.get("ingredient_order") or 999):
            if i["ingredient_id"] in shared_ids and i["ingredient_id"] not in names:
                names[i["ingredient_id"]] = i["standard_name"]
    counts = [len({i["ingredient_id"] for i in c["ingredients"] if i["ingredient_id"] is not None}) for c in columns]
    ta, tb = _tags(columns[0]), _tags(columns[1])

    return {
        "ok": True,
        "comparison_id": comparison_id,
        "products": [
            {"product_id": c["product"]["product_id"], "name": _name(c), "category": c["product"]["category"],
             "ingredient_count": len(c["ingredients"]), "functional_tags": _tags(c),
             "fragrance_listed": c["fragrance_status"] == "listed",
             "allergens": [x["allergen_name"] for x in c["allergens"]], "allergen_count": len(c["allergens"])}
            for c in columns
        ],
        "shared_count": len(shared_ids),
        "shared_ingredients": list(names.values()),
        "function_tag_overlap": [t for t in ta if t in tb],
        "a_only_tags": [t for t in ta if t not in tb],
        "b_only_tags": [t for t in tb if t not in ta],
        "same_category": columns[0]["product"]["category"] == columns[1]["product"]["category"],
        # B안(명세서 룰북 05) 지표: 문장에는 쓰지 않고 facts에만 둔다
        "overlap_rate": round(len(shared_ids) / min(counts), 2) if min(counts) else 0.0,
    }

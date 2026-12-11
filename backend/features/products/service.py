"""products 기능의 핵심 로직 (공통규칙 3.2). FastAPI 코드와 HTML은 넣지 않는다.

- 4-1 제품 검색: search_products()
- 4-2 제품 한 개의 사실 정보(ProductFacts, API 명세서 3-3): get_product_facts()
  제품 간 비교(4-11)와 통합 분석 #3도 이 함수를 쓴다. 판정은 넣지 않고 데이터에 있는 사실만 담는다.
"""

from sqlalchemy.orm import Session

from backend.common.errors import AppError
from backend.features.products import repository
from backend.features.products.ingredient_text import split_ingredients

DEFAULT_SIZE = 20
MAX_SIZE = 50

# 향료 표기 판정에 쓰는 이름 (공통규칙 2.5.2: 전성분에 "향료"가 한 성분으로 정확히 적혀 있으면 listed)
# ❓ `향료(0.05%)`, `조합향료`를 넣을지는 M이 정하는 중 (데이터 약속 6장 #8). 정해지면 여기만 바꾼다.
FRAGRANCE_NAMES = {"향료"}


def search_products(
    db: Session,
    q: str | None = None,
    brand: str | None = None,
    category: str | None = None,
    page: int = 1,
    size: int = DEFAULT_SIZE,
) -> dict:
    """4-1. 검색어의 낱말(띄어쓰기로 나눔)이 모두 제품명이나 브랜드에 들어 있으면 찾는다.

    검색어가 없으면 전체 목록. 결과가 없어도 오류가 아니다 (items: [], total: 0).
    """
    words = (q or "").split()
    items, total = repository.search(
        db, words, (brand or "").strip() or None, (category or "").strip() or None, size, (page - 1) * size
    )
    return {"items": items, "total": total, "page": page, "size": size}


def get_summaries(db: Session, product_ids: list[int]) -> list[dict]:
    """번호 순서대로 제품 카드 정보 (ProductSummary). 없는 번호는 빠진다."""
    found = repository.select_summaries(db, product_ids)
    return [found[pid] for pid in product_ids if pid in found]


def fragrance_status(ingredients_raw: str | None) -> str:
    """향료 표기 (공통규칙 1.5·2.5.2): listed / not_listed / unknown(전성분 없음)."""
    parts = split_ingredients(ingredients_raw)
    if not parts:
        return "unknown"
    return "listed" if any(p.strip() in FRAGRANCE_NAMES for p in parts) else "not_listed"


def _ingredients(db: Session, product_id: int, ingredients_raw: str | None) -> list[dict]:
    """성분 목록. 제품-성분 연결이 있으면 그대로, 없으면 원문을 나눠서 모두 unconfirmed로 (빼지 않음)."""
    rows = repository.select_ingredients(db, product_id)
    if rows:
        return rows
    return [
        {
            "ingredient_order": order,
            "raw_ingredient_name": name,
            "ingredient_id": None,
            "standard_name": None,
            "mapping_status": "unconfirmed",
        }
        for order, name in enumerate(split_ingredients(ingredients_raw), start=1)
    ]


def _functional_tags(db: Session, product_id: int, check_status: str) -> list[dict]:
    """트랙 A 태그. registered일 때만 채우고, 인정 성분은 가나다순 (API 명세서 3-3)."""
    if check_status != "registered":
        return []
    tags = []
    for row in repository.select_functional_claims(db, product_id):
        names = [n.strip() for n in (row["active_ingredient"] or "").split("|") if n.strip()]
        tags.append(
            {
                "function_id": row["function_id"],
                "function_name": row["function_name"],
                "ingredient_names": sorted(names),
                "is_estimated": bool(row["is_estimated"]),
                "source_id": row["source_id"],
            }
        )
    return tags


def get_product_facts(db: Session, product_id: int) -> dict:
    """4-2 ProductFacts (API 명세서 3-3). 없는 제품이면 PRODUCT_NOT_FOUND."""
    row = repository.select_product(db, product_id)
    if row is None:
        raise AppError("PRODUCT_NOT_FOUND")
    raw = row["ingredients_raw"] or None
    summary_keys = ("product_id", "product_name", "brand", "category", "volume", "image_url", "verification_status")
    source = repository.select_source(db, row["source_id"])
    return {
        "product": {k: row[k] for k in summary_keys},
        "product_version": row["product_version"],
        "ingredients_raw": raw,
        "ingredients": _ingredients(db, product_id, raw) if raw else [],
        "functional_check_status": row["functional_check_status"],
        "functional_checked_at": row["functional_checked_at"],
        "functional_tags": _functional_tags(db, product_id, row["functional_check_status"]),
        "allergens": repository.select_allergens(db, product_id) if raw else [],
        "fragrance_status": fragrance_status(raw),
        "general_tags": None,  # ⏸ 트랙 B 자리. 화면에 "준비 중"
        "source": {"source_url": source["source_url"], "accessed_at": source["accessed_at"]} if source else None,
    }

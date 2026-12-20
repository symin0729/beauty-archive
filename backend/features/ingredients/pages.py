"""ingredients 기능의 화면 주소 (API 명세서 5장, MVP 범위 S9, H-8).

- `GET /ingredients`                  성분 검색: 검색 전에는 기능성 고시 성분·알레르기 유발 성분 묶음
- `GET /ingredients/{ingredient_id}`  성분 상세: 사실 정보와 이 성분이 든 제품 목록 (제품 → `/products/{id}`)
템플릿은 H가 만든다. 없으면 넘길 값을 그대로 보여 주는 임시 화면이 뜬다 (common/templates.render).
"""

from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from backend.common.auth import require_user_id
from backend.common.db import get_db
from backend.common.templates import render
from backend.features.ingredients import service
from backend.features.vanity import service as vanity_service

router = APIRouter(include_in_schema=False)

def _is_safe_internal_url(url: str | None) -> bool:
    """오픈 리다이렉트 방지: 내부 상대 경로만 허용."""
    if not url:
        return False
    return url.startswith("/") and not url.startswith("//") and not url.startswith("/\\")


SEARCH_TEMPLATE = "features/ingredients/search.html"
DETAIL_TEMPLATE = "features/ingredients/detail.html"


@router.get("/ingredients")
def ingredient_search_page(
    request: Request,
    q: str | None = None,
    category: str | None = None,
    page: int = Query(1, ge=1),
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    q = (q or "").strip()
    category = (category or "").strip().lower()
    if category not in ("all", "functional", "allergen", "oil"):
        category = "all" if category else ""

    if q or (category and category != "all"):
        cat_filter = category if category != "all" else None
        result = service.search_ingredients(db, q=q, category=cat_filter, page=page)
        groups = {"functional_ingredients": [], "allergen_ingredients": [], "oil_ingredients": []}
        initial_items = []
    else:
        result = {"items": [], "total": 0, "page": page, "size": service.DEFAULT_SIZE}
        marks = service.ingredient_marks(db)
        groups = service.ingredient_groups(db, marks)
        all_res = service.search_ingredients(db, q=None, page=page, marks=marks)
        initial_items = all_res["items"]
        result["total"] = all_res["total"]

    has_more = page * result["size"] < result["total"]
    params = {}
    if q:
        params["q"] = q
    if category and category != "all":
        params["category"] = category
    params["page"] = page + 1

    raw_back = request.query_params.get("back_url")
    from_param = request.query_params.get("from")
    if raw_back and _is_safe_internal_url(raw_back):
        back_url = raw_back
    elif from_param == "home":
        back_url = "/home"
    elif from_param == "explore":
        back_url = "/explore"
    else:
        back_url = "/explore"

    return render(request, SEARCH_TEMPLATE, {
        **result,  # 4-23 응답 펼침: items, total, page, size (검색 전에는 빈 목록)
        **groups,  # 검색 전 처음 화면 묶음 (검색 중에는 빈 목록)
        "initial_items": initial_items,
        "q": q,
        "category": category or "all",
        "has_more": has_more,
        "next_page_url": "/ingredients?" + urlencode(params),
        "back_url": back_url,
    })


@router.get("/ingredients/{ingredient_id}")
def ingredient_detail_page(
    request: Request,
    ingredient_id: int,
    page: int = Query(1, ge=1),
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    """없는 성분이면 INGREDIENT_NOT_FOUND(404) 공통 안내 화면."""
    detail = service.get_ingredient_detail(db, ingredient_id, page=page)
    total = detail["ingredient"]["product_count"]
    raw_back = request.query_params.get("back_url")
    from_param = request.query_params.get("from")
    if raw_back and _is_safe_internal_url(raw_back):
        back_url = raw_back
    elif from_param == "home":
        back_url = "/home"
    elif from_param == "explore":
        back_url = "/explore"
    elif from_param == "search":
        back_url = "/search?purpose=explore"
    else:
        back_url = "/ingredients"

    return render(request, DETAIL_TEMPLATE, {
        **detail,  # 4-24 응답 펼침: ingredient, aliases, kcia_definition, products, page, size
        "has_more": page * detail["size"] < total,
        "next_page_url": f"/ingredients/{ingredient_id}?" + urlencode({"page": page + 1}),
        "vanity_product_ids": vanity_service.product_ids(db, user_id),
        "back_url": back_url,
    })

"""products 기능의 화면 주소 (공통규칙 3.2, API 명세서 5장, 화면설계서 8-6·8-9·8-11).

`GET /search` 하나를 세 곳에서 쓴다. `purpose`에 따라 결과 카드의 버튼만 바뀐다.
- `vanity`  화장대에 추가 (S-01-1)
- `compare` 제품 간 비교 담기 (S-03). 기준·담은 제품은 주소 값으로 들고 다닌다. `purpose`가 없으면 이것
- `replace` 바꿔 넣을 새 제품 고르기 (S-02-1, Should). `category`로 결과를 거른다
"""

from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from backend.common.auth import require_user_id
from backend.common.db import get_db
from backend.config import CATEGORY_LABELS
from backend.common.templates import render
from backend.features.products import service
from backend.features.vanity import service as vanity_service

router = APIRouter(include_in_schema=False)

SEARCH_TEMPLATE = "features/products/search.html"
PURPOSES = ("vanity", "replace", "compare")
COMPARE_MAX = 3  # 기준 포함 최대 3개 (화면설계서 8-9)


def _url(params: dict) -> str:
    """/search 주소 만들기. 빈 값은 빼고, 목록은 같은 이름을 여러 번 (예: product_ids=1&product_ids=2)."""
    clean = {k: v for k, v in params.items() if v not in (None, "", [])}
    return "/search?" + urlencode(clean, doseq=True)


@router.get("/search")
def search_page(
    request: Request,
    q: str | None = None,
    purpose: str | None = None,
    page: int = Query(1, ge=1),
    category: str | None = None,
    routine_type: str | None = None,
    base_product_id: int | None = None,
    product_ids: list[int] = Query([]),
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    purpose = purpose if purpose in PURPOSES else "compare"
    q = (q or "").strip()
    category = category if category in CATEGORY_LABELS else None

    # 비교 담기: 기준과 겹치거나 같은 번호 두 번, 칸 수를 넘는 것은 버린다
    picked: list[int] = []
    if purpose == "compare":
        for pid in product_ids:
            if pid != base_product_id and pid not in picked and len(picked) < COMPARE_MAX - 1:
                picked.append(pid)

    # 검색 전에는 전체 카탈로그를 나열하지 않는다. 화장대 목록과 검색 결과를 구분한다.
    result = service.search_products(
        db, q=q or None, category=category, page=page, size=service.DEFAULT_SIZE
    ) if q or category else {"items": [], "total": 0, "page": page, "size": service.DEFAULT_SIZE}
    keep = {"purpose": purpose, "q": q, "category": category,
            "routine_type": routine_type if purpose == "replace" else None}
    compare_keep = {"base_product_id": base_product_id, "product_ids": picked} if purpose == "compare" else {}

    context: dict = {
        **result,  # 4-1 응답 펼침: items, total, page, size
        "q": q,
        "purpose": purpose,
        "has_more": page * result["size"] < result["total"],
        "next_page_url": _url({**keep, **compare_keep, "page": page + 1}),
        "vanity_product_ids": vanity_service.product_ids(db, user_id) if purpose == "vanity" else [],
        "category": keep["category"],
        "routine_type": keep["routine_type"],
    }

    if purpose == "compare":
        base = service.get_summaries(db, [base_product_id]) if base_product_id else []
        context["base_product"] = base[0] if base else None
        context["compare_products"] = service.get_summaries(db, picked)
        can_add = context["base_product"] is not None and len(picked) < COMPARE_MAX - 1
        context["can_add"] = can_add
        context["compare_ready"] = context["base_product"] is not None and len(picked) >= 1
        # 카드 버튼 주소: 기준이 없으면 "기준으로 지정", 있으면 "비교에 담기" (이미 담은 제품은 없음)
        chosen = set(picked) | ({base_product_id} if base_product_id else set())
        actions = {}
        for item in result["items"]:
            pid = item["product_id"]
            if pid in chosen:
                continue
            if context["base_product"] is None:
                actions[pid] = _url({**keep, "base_product_id": pid, "product_ids": picked})
            elif can_add:
                actions[pid] = _url({**keep, "base_product_id": base_product_id, "product_ids": picked + [pid]})
        context["action_urls"] = actions
        # [빼기] 주소
        removes = {}
        if base_product_id:
            removes[base_product_id] = _url({**keep, "product_ids": picked})
        for pid in picked:
            removes[pid] = _url({**keep, "base_product_id": base_product_id, "product_ids": [p for p in picked if p != pid]})
        context["remove_urls"] = removes

    return render(request, SEARCH_TEMPLATE, context)

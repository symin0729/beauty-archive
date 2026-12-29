"""vanity 기능의 화면 주소 (공통규칙 3.2, API 명세서 5장, 화면설계서 8-4·8-5·8-7).

- `GET /vanity`                 내 화장대 (메인). `?routine=sub1` 루틴 탭 🔶, `?mode=select` 선택 삭제 🔶
- `GET /vanity/add`             넣을 루틴 고르기
- `POST /vanity/add`            화장대에 추가 (+ 고른 루틴에 넣기, 자리에 있던 제품은 바꿈) → /vanity
- `POST /vanity/delete`         삭제. 먼저 확인 화면, `confirmed=yes`면 지우고 /vanity
- `POST /routines/{routine_type}/add`                  루틴에 넣기. 자리에 다른 제품이 있으면 확인 화면 (`replace=yes`로 다시)
- `POST /routines/{routine_type}/{product_id}/remove`  루틴에서 빼기
"""

import json
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, Form, Query, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.orm import Session

from backend.common.auth import require_user_id
from backend.common.db import get_db
from backend.common.errors import AppError
from backend.common.templates import render
from backend.config import ROUTINE_STEPS, ROUTINE_TYPES
from backend.features.products import service as products_service
from backend.features.profile import service as profile_service
from backend.features.vanity import service

router = APIRouter(include_in_schema=False)

VANITY_TEMPLATE = "features/vanity/vanity.html"
ADD_TEMPLATE = "features/vanity/add.html"
CONFIRM_TEMPLATE = "common/components/confirm.html"
DETAIL_TEMPLATE = "features/vanity/detail.html"


def _vanity_url(routine_type: str | None = None) -> str:
    return f"/vanity?routine={routine_type}" if routine_type and routine_type not in ("day", "main") else "/vanity"


# ── S-01 내 화장대 ─────────────────────────────────────────


def _vanity_page(
    request: Request, db: Session, user_id: int, routine: str | None, mode: str | None,
    errors: dict[str, str], status_code: int = 200,
) -> Response:
    """4-3 응답 펼침 + nickname(4-12) + 🔶 routine(지금 탭), mode, select_groups, errors (API 명세서 5-2)."""
    data = service.get_vanity(db, user_id)
    context = {
        **data,
        "nickname": profile_service.get_profile(db, user_id)["nickname"],
        "routine": routine if routine in ROUTINE_TYPES else "day",
        "mode": "select" if mode == "select" else None,
        "errors": errors,
    }
    context["owned_groups"] = _select_groups(db, user_id, data)
    if context["mode"] == "select":
        context["select_groups"] = context["owned_groups"]
    return render(request, VANITY_TEMPLATE, context, status_code)


def _select_groups(db: Session, user_id: int, data: dict) -> list[dict]:
    """선택 삭제(화면설계서 8-5): 루틴 제품 + 그 외 보유 제품을 카테고리별로, 같은 제품은 한 번.
    items마다 그 제품이 들어 있는 루틴(routine_types)을 함께 준다."""
    in_routines = service.routines_of(db, user_id)
    cards: dict[int, dict] = {}
    for routine in data["routines"]:
        for step in routine["steps"]:
            for p in step.get("products", []):
                cards[p["product_id"]] = p
            if step.get("product"):
                cards[step["product"]["product_id"]] = step["product"]
    for group in data["other_products"]:
        for item in group["items"]:
            cards[item["product"]["product_id"]] = item["product"]
    groups: dict[str, list[dict]] = {}
    for pid, card in cards.items():
        groups.setdefault(card["category"], []).append({"product": card, "routine_types": in_routines.get(pid, [])})
    order = [c for c in ROUTINE_STEPS if c in groups] + [c for c in groups if c not in ROUTINE_STEPS]
    return [{"category": c, "items": groups[c]} for c in order]


@router.get("/vanity")
def vanity_page(
    request: Request,
    routine: str | None = None,
    mode: str | None = None,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    return _vanity_page(request, db, user_id, routine, mode, errors={})


# ── 넣을 루틴 고르기 → 화장대에 추가 ─────────────────────────


@router.get("/vanity/add")
def add_page(
    request: Request,
    product_id: int = Query(...),
    return_to: str | None = None,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    """🔶 넘기는 값: product, already_in_vanity, can_use_routine, slots (API 명세서 5-2)."""
    # 검색 화면으로만 돌아가게 제한한다. 외부 주소와 다른 화면은 허용하지 않는다.
    target = urlsplit(return_to or '')
    search_return = return_to if not target.scheme and not target.netloc and target.path == '/search' and '\\' not in (return_to or '') and not any(ord(c) < 32 for c in (return_to or '')) else '/search?purpose=vanity'
    found = products_service.get_summaries(db, [product_id])
    if not found:
        raise AppError("PRODUCT_NOT_FOUND")
    product = found[0]
    can_use_routine = product["category"] in ROUTINE_STEPS
    context = {
        "product": product,
        "return_to": search_return,
        "already_in_vanity": product_id in service.product_ids(db, user_id),
        "can_use_routine": can_use_routine,
        # 루틴마다 그 단계의 지금 제품 (없으면 null). 5단계 밖 카테고리면 []
        "slots": service.slots_for(db, user_id, product["category"]) if can_use_routine else [],
    }
    return render(request, ADD_TEMPLATE, context)


@router.post("/vanity/add")
def add_product(
    product_id: int = Form(...),
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    # 검색 화면에서는 화장대에만 추가한다. 루틴 배치는 별도 루틴 관리에서 처리한다.
    service.add_product(db, user_id, product_id, [], replace=False)
    return RedirectResponse("/vanity", status_code=303)


# ── 삭제 (카드 한 개, 선택 삭제 둘 다) ─────────────────────


@router.post("/vanity/delete")
def delete_products(
    request: Request,
    product_ids: list[int] = Form([]),
    confirmed: str | None = Form(None),
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    if not product_ids:
        # 아무것도 안 고름 → 선택 삭제 화면에 안내 (API 명세서 5-1)
        return _vanity_page(
            request, db, user_id, None, "select", {"product_ids": "삭제할 제품을 골라 주세요"}, status_code=422
        )
    if confirmed != "yes":
        owned = set(service.product_ids(db, user_id))
        if any(pid not in owned for pid in product_ids):
            raise AppError("NOT_IN_VANITY")
        # 확인 화면은 아무것도 바꾸지 않는다 (API 명세서 5장)
        context = {
            "message": service.delete_message(db, user_id, product_ids),
            "action": "/vanity/delete",
            "confirm_label": "삭제",
            "hidden": [{"name": "product_ids", "value": str(pid)} for pid in dict.fromkeys(product_ids)]
            + [{"name": "confirmed", "value": "yes"}],
            "cancel_url": "/vanity",
        }
        return render(request, CONFIRM_TEMPLATE, context)
    service.delete_products(db, user_id, product_ids)
    return RedirectResponse("/vanity", status_code=303)


@router.post("/vanity/add-multiple")
async def add_multiple_products(
    request: Request,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    """선택된 여러 제품과 아침/저녁 루틴 배정을 한 번에 화장대에 등록."""
    content_type = request.headers.get("content-type", "")
    items = []
    if "application/json" in content_type:
        body = await request.json()
        items = body.get("items", [])
    else:
        form = await request.form()
        items_raw = form.get("items_json")
        if items_raw:
            items = json.loads(items_raw)
        else:
            pids = form.getlist("product_ids")
            for pid in pids:
                rts = []
                if form.get(f"routine_{pid}_morning") == "1" or form.get(f"morning_{pid}") == "1":
                    rts.append("main")
                if form.get(f"routine_{pid}_night") == "1" or form.get(f"night_{pid}") == "1":
                    rts.append("sub1")
                items.append({"product_id": int(pid), "routine_types": rts})

    service.add_products_batch(db, user_id, items, replace=True)
    return RedirectResponse("/vanity", status_code=303)


# ── 화장대 제품 상세 및 관리 ──────────────────────────────


@router.get("/vanity/products/{product_id}")
def vanity_product_detail_page(
    request: Request,
    product_id: int,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    data = service.get_vanity_product_detail(db, user_id, product_id)
    return render(
        request,
        DETAIL_TEMPLATE,
        {
            **data,
            "back_url": request.query_params.get("back_url") or "/vanity",
        },
    )


@router.post("/vanity/products/{product_id}/update")
def update_vanity_product(
    product_id: int,
    opened_at: str | None = Form(None),
    expiration_date: str | None = Form(None),
    rating: int | None = Form(None),
    user_notes: str | None = Form(None),
    season: str | None = Form(None),
    is_stored: str | None = Form(None),
    is_finished: str | None = Form(None),
    is_morning: str | None = Form(None),
    is_night: str | None = Form(None),
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    service.update_vanity_product_detail(
        db,
        user_id,
        product_id,
        opened_at=opened_at,
        expiration_date=expiration_date,
        rating=rating,
        user_notes=user_notes,
        season=season,
        is_stored=is_stored in ("1", "true", "yes", "on"),
        is_finished=is_finished in ("1", "true", "yes", "on"),
        is_morning=is_morning in ("1", "true", "yes", "on"),
        is_night=is_night in ("1", "true", "yes", "on"),
    )
    return RedirectResponse(f"/vanity/products/{product_id}?saved=1", status_code=303)


@router.post("/vanity/products/{product_id}/finish")
def finish_vanity_product(
    product_id: int,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    service.finish_product(db, user_id, product_id)
    return RedirectResponse(f"/vanity/products/{product_id}?saved=1", status_code=303)


@router.post("/vanity/products/{product_id}/restore")
def restore_vanity_product(
    product_id: int,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    service.restore_product(db, user_id, product_id)
    return RedirectResponse(f"/vanity/products/{product_id}?saved=1", status_code=303)


# ── 루틴에 넣기·빼기 ──────────────────────────────────────


@router.post("/routines/{routine_type}/add")
def put_in_routine(
    request: Request,
    routine_type: str,
    product_id: int = Form(...),
    replace: str | None = Form(None),
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    try:
        service.put_in_routine(db, user_id, routine_type, product_id, replace=replace == "yes")
    except AppError as error:
        if error.code != "ROUTINE_STEP_OCCUPIED":
            raise
        # 자리에 다른 제품이 있음 → [바꾸기] [취소] (API 명세서 5장). [바꾸기]는 replace=yes로 다시 보냄
        context = {
            "message": error.message,
            "action": f"/routines/{routine_type}/add",
            "confirm_label": "바꾸기",
            "hidden": [{"name": "product_id", "value": str(product_id)}, {"name": "replace", "value": "yes"}],
            "cancel_url": _vanity_url(routine_type),
        }
        return render(request, CONFIRM_TEMPLATE, context)
    return RedirectResponse(_vanity_url(routine_type), status_code=303)


@router.post("/routines/{routine_type}/{product_id}/remove")
def remove_from_routine(
    routine_type: str, product_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)
) -> Response:
    service.remove_from_routine(db, user_id, routine_type, product_id)
    return RedirectResponse(_vanity_url(routine_type), status_code=303)

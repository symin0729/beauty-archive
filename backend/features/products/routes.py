"""products 기능의 JSON API (공통규칙 3.2, API 명세서 4-1·4-2)."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.common.auth import get_current_user_id, require_user_id
from backend.common.db import get_db
from backend.features.products import service
from backend.features.products.schemas import (
    ProductAlternativesOut,
    ProductDetail,
    ProductRegistrationRequestIn,
    ProductRegistrationRequestOut,
    ProductSearch,
    ProductUsageLogIn,
    ProductUsageLogOut,
    ProductUsageLogList,
)
from backend.features.vanity import service as vanity_service

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=ProductSearch, summary="4-1 제품 검색")
def search_products(
    q: str | None = None,
    brand: str | None = None,
    category: str | None = None,
    page: int = Query(1, ge=1),
    size: int = Query(service.DEFAULT_SIZE, ge=1, le=service.MAX_SIZE),
    sort: str = Query("default"),
    functional: str | None = Query(None),
    allergen_free: bool = Query(False),
    db: Session = Depends(get_db),
):
    return service.search_products(
        db,
        q=q,
        brand=brand,
        category=category,
        page=page,
        size=size,
        sort=sort,
        functional=functional,
        allergen_free=allergen_free,
    )


@router.get("/{product_id}", response_model=ProductDetail, summary="4-2 제품 정보 (분석은 하지 않음)")
def get_product(
    product_id: int, user_id: int | None = Depends(get_current_user_id), db: Session = Depends(get_db)
):
    facts = service.get_product_facts(db, product_id)
    facts["in_vanity"] = product_id in vanity_service.product_ids(db, user_id)
    facts["my_latest_usage_log"] = service.get_latest_usage_log(db, user_id, product_id) if user_id else None
    return facts


@router.get(
    "/{product_id}/alternatives",
    response_model=ProductAlternativesOut,
    summary="4-35 대체 상품(다른 제품 찾아보기) 탐색 (v2 D10)",
)
def get_product_alternatives(
    product_id: int,
    category: str | None = None,
    functional: str | None = None,
    same_functional: bool = False,
    allergen_free: bool = False,
    fragrance_free: bool = False,
    min_price: int | None = Query(None, ge=0),
    max_price: int | None = Query(None, ge=0),
    sort: str = "default",
    page: int = Query(1, ge=1),
    size: int = Query(service.DEFAULT_SIZE, ge=1, le=service.MAX_SIZE),
    db: Session = Depends(get_db),
):
    return service.get_product_alternatives(
        db,
        product_id=product_id,
        category=category,
        functional=functional,
        same_functional=same_functional,
        allergen_free=allergen_free,
        fragrance_free=fragrance_free,
        min_price=min_price,
        max_price=max_price,
        sort=sort,
        page=page,
        size=size,
    )


@router.post("/request", response_model=ProductRegistrationRequestOut, summary="미등록 제품 등록 요청")
def request_product_registration(
    body: ProductRegistrationRequestIn,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
):
    return service.submit_registration_request(
        db,
        user_id=user_id,
        brand=body.brand,
        product_name=body.product_name,
        category=body.category,
        product_url=body.product_url,
        comment=body.comment,
    )


@router.post(
    "/{product_id}/usage-logs",
    response_model=ProductUsageLogOut,
    status_code=201,
    summary="제품 사용 기록 등록 (v2 V1)",
)
def create_usage_log(
    product_id: int,
    body: ProductUsageLogIn,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
):
    return service.create_usage_log(db, user_id, product_id, body)


@router.get(
    "/{product_id}/usage-logs",
    response_model=ProductUsageLogList,
    summary="제품 사용 기록 목록 조회 (v2 V1)",
)
def get_usage_logs(
    product_id: int,
    user_id: int | None = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return service.get_usage_logs(db, user_id, product_id)


@router.put(
    "/{product_id}/usage-logs/{log_id}",
    response_model=ProductUsageLogOut,
    summary="제품 사용 기록 수정 (v2 V3)",
)
@router.patch(
    "/{product_id}/usage-logs/{log_id}",
    response_model=ProductUsageLogOut,
    summary="제품 사용 기록 수정 (v2 V3)",
)
def update_usage_log(
    product_id: int,
    log_id: int,
    body: ProductUsageLogIn,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
):
    return service.update_usage_log(db, user_id, product_id, log_id, body)


@router.delete(
    "/{product_id}/usage-logs/{log_id}",
    summary="제품 사용 기록 삭제 (v2 V3)",
)
def delete_usage_log(
    product_id: int,
    log_id: int,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
):
    service.delete_usage_log(db, user_id, log_id)
    return {"ok": True}


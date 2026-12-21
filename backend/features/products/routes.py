"""products 기능의 JSON API (공통규칙 3.2, API 명세서 4-1·4-2)."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.common.auth import get_current_user_id, require_user_id
from backend.common.db import get_db
from backend.features.products import service
from backend.features.products.schemas import (
    ProductDetail,
    ProductRegistrationRequestIn,
    ProductRegistrationRequestOut,
    ProductSearch,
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
    return facts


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

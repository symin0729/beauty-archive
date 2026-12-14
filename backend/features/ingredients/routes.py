"""ingredients 기능의 JSON API (공통규칙 3.2, API 명세서 4-23·4-24, MVP 범위 S9)."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.common.db import get_db
from backend.features.ingredients import service
from backend.features.ingredients.schemas import IngredientDetail, IngredientSearch

router = APIRouter(prefix="/api/ingredients", tags=["ingredients"])


@router.get("", response_model=IngredientSearch, summary="4-23 성분 검색 (Should S9)")
def search_ingredients(
    q: str | None = None,
    category: str | None = None,
    page: int = Query(1, ge=1),
    size: int = Query(service.DEFAULT_SIZE, ge=1, le=service.MAX_SIZE),
    db: Session = Depends(get_db),
):
    return service.search_ingredients(db, q=q, category=category, page=page, size=size)


@router.get("/{ingredient_id}", response_model=IngredientDetail, summary="4-24 성분 상세와 이 성분이 든 제품 (Should S9)")
def get_ingredient(
    ingredient_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(service.DEFAULT_SIZE, ge=1, le=service.MAX_SIZE),
    db: Session = Depends(get_db),
):
    return service.get_ingredient_detail(db, ingredient_id, page=page, size=size)

"""vanity 기능의 JSON API (공통규칙 3.2, API 명세서 4-3~4-7·4-20)."""

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from backend.common.auth import require_user_id
from backend.common.db import get_db
from backend.features.vanity import service
from backend.features.vanity.schemas import (
    AddIn,
    AddOut,
    DeleteIn,
    DeleteOut,
    FinishProductOut,
    RestoreProductOut,
    RoutineItemIn,
    RoutineOut,
    Vanity,
)

router = APIRouter(prefix="/api/vanity", tags=["vanity"])
routines_router = APIRouter(prefix="/api/routines", tags=["vanity"])


@router.get("", response_model=Vanity, summary="4-3 내 화장대")
def get_vanity(user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.get_vanity(db, user_id)


@router.post("", response_model=AddOut, status_code=201, summary="4-4 화장대에 추가 (+ 루틴에 넣기)")
def add_product(body: AddIn, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.add_product(db, user_id, body.product_id, body.routine_types, body.replace)


@router.post("/batch", status_code=201, summary="여러 제품 화장대 일괄 등록 (+ 루틴 배정)")
def add_products_batch(body: dict, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    items = body.get("items", [])
    return service.add_products_batch(db, user_id, items, replace=True)


@router.post("/delete", response_model=DeleteOut, summary="4-20 여러 개 골라 삭제")
def delete_products(body: DeleteIn, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.delete_products(db, user_id, body.product_ids)


@router.delete("/{product_id}", status_code=204, summary="4-5 한 개 삭제 (모든 루틴에서도 빠짐)")
def delete_product(product_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    service.delete_products(db, user_id, [product_id])
    return Response(status_code=204)


@router.post("/{product_id}/finish", response_model=FinishProductOut, summary="4-31 다 썼어요 전환 (단축 경로)")
@router.patch("/{product_id}/finish", response_model=FinishProductOut, summary="4-31 다 썼어요 전환 (PATCH 단축 경로)")
@router.post("/products/{product_id}/finish", response_model=FinishProductOut, summary="4-31 다 썼어요 전환")
@router.patch("/products/{product_id}/finish", response_model=FinishProductOut, summary="4-31 다 썼어요 전환 (PATCH)")
def finish_product(product_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.finish_product(db, user_id, product_id)


@router.post("/{product_id}/restore", response_model=RestoreProductOut, summary="4-32 다 썼어요 복원 (단축 경로)")
@router.patch("/{product_id}/restore", response_model=RestoreProductOut, summary="4-32 다 썼어요 복원 (PATCH 단축 경로)")
@router.post("/products/{product_id}/restore", response_model=RestoreProductOut, summary="4-32 다 썼어요 복원")
@router.patch("/products/{product_id}/restore", response_model=RestoreProductOut, summary="4-32 다 썼어요 복원 (PATCH)")
def restore_product(product_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.restore_product(db, user_id, product_id)


@routines_router.post("/{routine_type}/items", response_model=RoutineOut, status_code=201, summary="4-6 루틴에 넣기")
def put_in_routine(
    routine_type: str, body: RoutineItemIn, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)
):
    return service.put_in_routine(db, user_id, routine_type, body.product_id, body.replace)


@routines_router.delete("/{routine_type}/items/{product_id}", status_code=204, summary="4-7 루틴에서 빼기")
def remove_from_routine(
    routine_type: str, product_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)
):
    service.remove_from_routine(db, user_id, routine_type, product_id)
    return Response(status_code=204)

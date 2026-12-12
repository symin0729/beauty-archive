"""profile 기능의 JSON API (공통규칙 3.2, API 명세서 4-12 ~ 4-15).

계산·검사는 service.py가 하고, 여기서는 부르고 돌려주기만 한다.
"""

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from backend.common.auth import GUEST_COOKIE, MEMBER_COOKIE, require_member_user_id, require_user_id
from backend.common.db import get_db
from backend.common.errors import AppError
from backend.features.profile import service
from backend.features.profile.schemas import Profile, ProfileIn, ProfileOptions

router = APIRouter(prefix="/api/profile", tags=["profile"])
me_router = APIRouter(prefix="/api/me", tags=["profile"])


@router.get("", response_model=Profile, summary="4-12 프로필 조회")
def get_profile(user_id: int = Depends(require_member_user_id), db: Session = Depends(get_db)):
    return service.get_profile(db, user_id)


@router.put("", response_model=Profile, summary="4-13 프로필 저장·수정")
def put_profile(body: ProfileIn, user_id: int = Depends(require_member_user_id), db: Session = Depends(get_db)):
    clean, errors = service.check_profile(db, body.model_dump())
    if errors:
        # 오류 모양은 API 명세서 2-2 그대로. message에는 화면과 같은 문구 중 첫 번째를 넣는다
        raise AppError("INVALID_REQUEST", message=next(iter(errors.values())))
    return service.save_profile(db, user_id, clean)


@router.delete("", status_code=204, summary="4-14 프로필 초기화")
def delete_profile(user_id: int = Depends(require_member_user_id), db: Session = Depends(get_db)):
    service.reset_profile(db, user_id)
    return Response(status_code=204)


@router.get("/options", response_model=ProfileOptions, summary="4-15 프로필 선택지")
def get_options(db: Session = Depends(get_db)):
    return service.get_options(db)


@me_router.delete("", status_code=204, summary="4-22 내 정보 전체 지우기")
def delete_me(user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    """사용자와 모든 데이터를 지우고 비회원 쿠키도 지운다. 되돌릴 수 없다."""
    service.delete_me(db, user_id)
    response = Response(status_code=204)
    response.delete_cookie(GUEST_COOKIE)
    response.delete_cookie(MEMBER_COOKIE)
    return response

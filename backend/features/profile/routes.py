"""profile 기능의 JSON API (공통규칙 3.2, API 명세서 4-12 ~ 4-15).

계산·검사는 service.py가 하고, 여기서는 부르고 돌려주기만 한다.
"""

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from backend.common.auth import GUEST_COOKIE, MEMBER_COOKIE, require_member_user_id, require_user_id
from backend.common.db import get_db
from backend.common.errors import AppError
from backend.features.profile import service
from backend.features.profile.schemas import (
    DiaryHistoryOut,
    DiaryRecordIn,
    DiaryRecordOut,
    Profile,
    ProfileIn,
    ProfileOptions,
    SkinConsentIn,
    SkinConsentOut,
)

router = APIRouter(prefix="/api/profile", tags=["profile"])
me_router = APIRouter(prefix="/api/me", tags=["profile"])
diary_router = APIRouter(prefix="/api/diary", tags=["diary"])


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


@me_router.get("/skin-consent", response_model=SkinConsentOut, summary="4-36 선택 피부 상태 정보 동의 상태 조회")
def get_skin_consent(user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    """선택 피부 상태 정보 수집·이용 동의 여부 및 동의 시각을 조회한다."""
    return service.get_skin_condition_consent(db, user_id)


@me_router.patch("/skin-consent", response_model=SkinConsentOut, summary="4-36 선택 피부 상태 정보 동의 상태 변경")
def patch_skin_consent(
    body: SkinConsentIn, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)
):
    """선택 피부 상태 정보 수집·이용 동의 여부를 변경한다 (동의/철회)."""
    return service.update_skin_condition_consent(db, user_id, body.skin_condition_agreed)


@me_router.delete("", status_code=204, summary="4-22 내 정보 전체 지우기")
def delete_me(user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    """사용자와 모든 데이터를 지우고 비회원 쿠키도 지운다. 되돌릴 수 없다."""
    service.delete_me(db, user_id)
    response = Response(status_code=204)
    response.delete_cookie(GUEST_COOKIE)
    response.delete_cookie(MEMBER_COOKIE)
    return response


# ── 다이어리 (아카이브) API ──────────────────────────────


@diary_router.get("/today", response_model=DiaryRecordOut | None, summary="오늘의 다이어리 기록 조회")
def get_today_record(user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    return service.get_today_diary_record(db, user_id)


@diary_router.post("", response_model=DiaryRecordOut, summary="다이어리 기록 저장 (생성/당일 수정)")
def save_diary_record(
    body: DiaryRecordIn, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)
):
    return service.save_diary_record(db, user_id, body.model_dump())


@diary_router.get("/history", response_model=DiaryHistoryOut, summary="과거 다이어리 기록 목록")
def get_diary_history(
    month: str | None = None,
    limit: int = 50,
    offset: int = 0,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
):
    return service.get_diary_history(db, user_id, limit=limit, offset=offset, month=month)


@diary_router.get("/date/{date_str}", response_model=DiaryRecordOut | None, summary="특정 날짜 기록 조회")
def get_diary_by_date(
    date_str: str, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)
):
    return service.get_diary_record_by_date(db, user_id, date_str)


@diary_router.get("/{note_id}", response_model=DiaryRecordOut, summary="다이어리 기록 상세 조회")
def get_diary_detail(
    note_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)
):
    return service.get_diary_record_by_id(db, user_id, note_id)


@diary_router.put("/{note_id}", response_model=DiaryRecordOut, summary="다이어리 기록 수정")
def update_diary_record(
    note_id: int,
    body: DiaryRecordIn,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
):
    return service.update_diary_record_by_id(db, user_id, note_id, body.model_dump())


@diary_router.delete("/{note_id}", status_code=204, summary="다이어리 기록 삭제")
def delete_diary_record(
    note_id: int, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)
):
    service.delete_diary_record_by_id(db, user_id, note_id)
    return Response(status_code=204)


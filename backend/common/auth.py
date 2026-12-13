"""지금 요청한 사람 찾기 (API 명세서 1-1, 공통규칙 3.1).

기능 코드는 사용자 번호가 필요하면 반드시 이 파일의 함수만 쓴다.
회원(소셜 로그인)과 비회원(쿠키)을 투명하게 구분하고 권한을 검사한다.

쓰는 법 (pages.py, routes.py):
    def vanity_page(request: Request, user_id: int = Depends(require_user_id)): ...
    def profile_page(request: Request, user_id: int = Depends(require_member_user_id)): ...
"""

import hashlib
import hmac
import os
import secrets

from fastapi import Depends, Request
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.common.db import get_db
from backend.common.errors import AppError
from backend.config import APP_ENV

# 비회원 쿠키 (API 명세서 1-1, 2026-12-11 M 결정)
GUEST_COOKIE = "ba_guest"
GUEST_COOKIE_MAX_AGE = 60 * 60 * 24 * 365  # 1년

# 회원 세션 쿠키 (API 명세서 1-1, 2026-12-12 반영)
MEMBER_COOKIE = "ba_member"
MEMBER_COOKIE_MAX_AGE = 60 * 60 * 24 * 30  # 30일

# 회원 쿠키 서명 키. 코드에 기본값을 두지 않는다 (공통규칙 AI 작업 규칙 "하지 않는 것" 8, H-4 검토).
# - 배포(production): .env에 AUTH_SECRET이 없으면 서버가 켜지지 않는다. 키를 아는 사람은 누구든 회원 쿠키를 만들 수 있기 때문.
# - 개발: 없으면 서버를 켤 때마다 새 무작위 키를 쓴다 (서버를 다시 켜면 회원 로그인이 풀림, 비회원은 그대로).
AUTH_SECRET = os.getenv("AUTH_SECRET") or ""
if not AUTH_SECRET:
    if APP_ENV == "production":
        raise RuntimeError("배포(APP_ENV=production)에서는 .env에 AUTH_SECRET을 꼭 넣어야 합니다 (.env.example 참고).")
    AUTH_SECRET = secrets.token_hex(32)


def hash_token(token: str) -> str:
    """DB에는 비회원 쿠키 값을 그대로 두지 않고 이 값(SHA-256)으로 저장한다."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def sign_member_id(user_id: int) -> str:
    """회원 user_id를 서명하여 안전한 쿠키 값을 만든다."""
    sig = hmac.new(AUTH_SECRET.encode("utf-8"), str(user_id).encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{user_id}:{sig}"


def verify_member_token(token: str) -> int | None:
    """회원 쿠키 값의 서명을 검증하고 user_id를 돌려준다."""
    try:
        parts = token.split(":")
        if len(parts) != 2:
            return None
        user_id_str, sig = parts
        expected = hmac.new(AUTH_SECRET.encode("utf-8"), user_id_str.encode("utf-8"), hashlib.sha256).hexdigest()
        if hmac.compare_digest(sig, expected):
            return int(user_id_str)
    except Exception:
        return None
    return None


def get_current_user_info(request: Request, db: Session = Depends(get_db)) -> dict | None:
    """현재 요청한 사용자의 식별자와 유형(guest / member)을 돌려준다.
    순서: 1. 로그인 회원(ba_member) → 2. 비회원(ba_guest) → 3. None
    """
    # 1. 회원 쿠키 확인
    member_token = request.cookies.get(MEMBER_COOKIE)
    if member_token:
        uid = verify_member_token(member_token)
        if uid is not None:
            row = db.execute(
                text("SELECT user_id, user_type FROM app_user WHERE user_id = :uid AND user_type = 'member'"),
                {"uid": uid},
            ).first()
            if row:
                return {"user_id": row[0], "user_type": row[1]}

    # 2. 비회원 쿠키 확인
    guest_token = request.cookies.get(GUEST_COOKIE)
    if guest_token:
        row = db.execute(
            text("SELECT user_id, user_type FROM app_user WHERE guest_token = :token"),
            {"token": hash_token(guest_token)},
        ).first()
        if row:
            return {"user_id": row[0], "user_type": row[1]}

    return None


def get_current_user_id(request: Request, db: Session = Depends(get_db)) -> int | None:
    """로그인 회원 → 비회원 쿠키 순으로 찾고, 없으면 None."""
    info = get_current_user_info(request, db)
    return info["user_id"] if info else None


def get_current_user_type(request: Request, db: Session = Depends(get_db)) -> str | None:
    """현재 사용자의 유형('guest', 'member') 또는 None."""
    info = get_current_user_info(request, db)
    return info["user_type"] if info else None


def require_user_id(user_id: int | None = Depends(get_current_user_id)) -> int:
    """사용자(회원 또는 비회원)가 꼭 있어야 하는 주소에서 쓴다. 없으면 NO_USER."""
    if user_id is None:
        raise AppError("NO_USER")
    return user_id


def require_member_user_id(request: Request, db: Session = Depends(get_db)) -> int:
    """회원 전용 기능에서 쓴다.
    - 미인증 상태: NO_USER (401 / 시작 화면 이동)
    - 비회원(guest): MEMBER_ONLY (403 / 로그인 안내 화면 이동)
    - 회원(member): user_id 반환
    """
    info = get_current_user_info(request, db)
    if info is None:
        raise AppError("NO_USER")
    if info["user_type"] != "member":
        raise AppError("MEMBER_ONLY")
    return info["user_id"]

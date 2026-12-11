"""지금 요청한 사람 찾기 (API 명세서 1-1, 공통규칙 3.1).

기능 코드는 사용자 번호가 필요하면 반드시 이 파일의 함수만 쓴다.
그래야 소셜 로그인을 붙일 때 이 파일만 고치면 된다.

쓰는 법 (pages.py, routes.py):
    def vanity_page(request: Request, user_id: int = Depends(require_user_id)): ...
"""

import hashlib

from fastapi import Depends, Request
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.common.db import get_db
from backend.common.errors import AppError

# 비회원 쿠키 (API 명세서 1-1, 2026-12-11 M 결정)
# 값은 추측할 수 없는 임의 문자열(guest_token). 사용자 번호를 그대로 넣지 않는다.
GUEST_COOKIE = "ba_guest"
GUEST_COOKIE_MAX_AGE = 60 * 60 * 24 * 365  # 1년. 보관 기간이 "지울 때까지"라서 길게 둔다


def hash_token(token: str) -> str:
    """DB에는 쿠키 값을 그대로 두지 않고 이 값(SHA-256)으로 저장한다.

    DB가 새어 나가도 그 값으로는 남의 쿠키를 만들 수 없다.
    토큰이 충분히 긴 임의 문자열이라 소금(salt) 없이 한 번 변환하면 된다.
    """
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def get_current_user_id(request: Request, db: Session = Depends(get_db)) -> int | None:
    """로그인 회원 → 비회원 쿠키 순으로 찾고, 없으면 None.

    로그인(Should)은 아직 없어서 지금은 비회원 쿠키만 본다.
    """
    token = request.cookies.get(GUEST_COOKIE)
    if not token:
        return None
    row = db.execute(
        text("SELECT user_id FROM app_user WHERE guest_token = :token"),
        {"token": hash_token(token)},
    ).first()
    # 쿠키는 있는데 사용자가 없으면(전체 지우기 뒤, DB를 다시 만든 뒤) 처음 온 사람으로 본다.
    return row[0] if row else None


def require_user_id(user_id: int | None = Depends(get_current_user_id)) -> int:
    """사용자가 꼭 있어야 하는 주소에서 쓴다. 없으면 NO_USER (화면은 `/`로 이동)."""
    if user_id is None:
        raise AppError("NO_USER")
    return user_id

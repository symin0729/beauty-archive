"""지금 요청한 사람 찾기 (API 명세서 1-1, 공통규칙 3.1).

기능 코드는 사용자 번호가 필요하면 반드시 이 파일의 함수만 쓴다.
그래야 로그인·비회원 쿠키를 만들 때 이 파일만 고치면 된다.
"""

from fastapi import Request

from backend.common.errors import AppError

# 로그인 구현 전 개발용 임시 규칙: 항상 개발용 사용자 1번 (API 명세서 1-1)
# TODO(M): POST /start에서 비회원 쿠키를 만들면, 쿠키 토큰으로 사용자를 찾도록 바꾼다.
DEV_USER_ID = 1


def get_current_user_id(request: Request) -> int | None:
    """로그인 회원 → 비회원 쿠키 순으로 찾고, 없으면 None."""
    return DEV_USER_ID


def require_user_id(request: Request) -> int:
    """사용자가 꼭 있어야 하는 주소에서 쓴다. 없으면 NO_USER (화면은 `/`로 이동)."""
    user_id = get_current_user_id(request)
    if user_id is None:
        raise AppError("NO_USER")
    return user_id

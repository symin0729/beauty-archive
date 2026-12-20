"""소셜 로그인 및 회원 인증 화면 주소 (API 명세서 1-1, 5장).

- `GET /auth/login-guide`      회원 전용 기능 접근 시 로그인 안내 화면.
- `GET /auth/login/{provider}` 소셜 로그인 시작 (카카오).
- `GET /auth/callback/{provider}` 소셜 로그인 콜백 (In-place Upgrade 또는 기존 회원 로그인).
- `POST /auth/logout`          로그아웃 후 시작 화면으로 이동.
"""

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from backend.common.auth import (
    GUEST_COOKIE,
    MEMBER_COOKIE,
    MEMBER_COOKIE_MAX_AGE,
    get_current_user_id,
    sign_member_id,
)
from backend.common.db import get_db
from backend.common.templates import render
from backend.common.errors import AppError
from backend.config import APP_ENV, MOCK_LOGIN_ENABLED, SOCIAL_PROVIDERS
from backend.features.auth import service

router = APIRouter(include_in_schema=False)

LOGIN_GUIDE_TEMPLATE = "features/auth/login_guide.html"
LOGIN_NOT_READY = "카카오 로그인은 준비 중이에요. 비회원으로 시작해 주세요."


def _check_login_allowed(provider: str) -> None:
    """모의 로그인은 개발에서만, 제공자는 SOCIAL_PROVIDERS만 (H-4 검토).

    진짜 카카오 연결이 생기기 전까지 배포에서는 로그인 주소가 동작하지 않는다.
    """
    if not MOCK_LOGIN_ENABLED or provider not in SOCIAL_PROVIDERS:
        raise AppError("INVALID_REQUEST", LOGIN_NOT_READY)


@router.get("/auth/login-guide")
def login_guide_page(request: Request, return_to: str = "/profile") -> Response:
    """회원 전용 기능 접근 시 친절한 로그인 안내 화면."""
    target = service.safe_return_to(return_to)
    return render(request, LOGIN_GUIDE_TEMPLATE, {"return_to": target})


@router.get("/auth/login/{provider}")
def social_login(request: Request, provider: str, return_to: str = service.DEFAULT_RETURN_TO) -> Response:
    """소셜 로그인 진입점.
    MVP / 테스트 단계에서는 모의 소셜 로그인 콜백으로 바로 연결할 수 있도록 지원합니다.
    """
    _check_login_allowed(provider)
    target = service.safe_return_to(return_to)
    mock_id = request.query_params.get("mock_id", f"{provider}_user_default")
    # OAuth 공급자 연동 시 인증 URL로 리다이렉트되지만, MVP에서는 콜백으로 직행
    return RedirectResponse(
        f"/auth/callback/{provider}?code={mock_id}&return_to={target}",
        status_code=303,
    )


@router.get("/auth/callback/{provider}")
def social_callback(
    request: Request,
    provider: str,
    code: str = "mock_user",
    return_to: str = service.DEFAULT_RETURN_TO,
    db: Session = Depends(get_db),
) -> Response:
    """소셜 로그인 콜백:
    - 비회원인 경우: In-place Upgrade를 통해 기존 app_user를 member로 승격 (데이터 완전 보존)
    - 기존 회원인 경우: 기존 회원 계정으로 로그인 (비회원 데이터와 합치지 않음)
    - ba_member 세션 쿠키 발급, ba_guest 쿠키 삭제
    """
    _check_login_allowed(provider)
    guest_user_id = get_current_user_id(request, db)
    social_user_id = code  # MVP에서는 code를 소셜 사용자 식별자로 매핑

    member_id, is_new = service.upgrade_or_login(db, guest_user_id, provider, social_user_id)

    target = service.safe_return_to(return_to)
    response = RedirectResponse(target, status_code=303)

    # ba_member 세션 쿠키 발급
    response.set_cookie(
        MEMBER_COOKIE,
        sign_member_id(member_id),
        max_age=MEMBER_COOKIE_MAX_AGE,
        httponly=True,
        samesite="lax",
        secure=APP_ENV == "production",
    )
    # 비회원 쿠키 제거
    response.delete_cookie(GUEST_COOKIE)
    return response


@router.post("/auth/logout")
def logout() -> Response:
    """로그아웃: 쿠키 삭제 후 시작 화면으로 이동."""
    response = RedirectResponse("/", status_code=303)
    response.headers["Clear-Site-Data"] = '"storage"'
    response.delete_cookie(MEMBER_COOKIE)
    response.delete_cookie(GUEST_COOKIE)
    return response

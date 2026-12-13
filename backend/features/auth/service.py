"""인증 및 회원 전환 서비스 (API 명세서 1-1, 2026-12-12 PM 승인).

- 신규 가입 시: In-place Upgrade (기존 app_user 레코드를 member로 승격, user_id 유지).
- 기존 회원 로그인 시: 비회원 데이터를 합치지 않고 기존 회원 계정으로 전환.
- safe_return_to: 오픈 리다이렉트 방지 내부 경로 화이트리스트 검증.
"""

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.common.errors import AppError

# 안전한 리턴 경로 허용 접두사
SAFE_PATH_PREFIXES = ("/home", "/products", "/vanity", "/profile", "/analysis", "/search", "/me", "/compare")
DEFAULT_RETURN_TO = "/home"  # 허용 안 된 주소면 홈으로 (H-6)


def safe_return_to(url: str | None) -> str:
    """오픈 리다이렉트 공격 방지: 내부 상대 경로만 허용한다."""
    if not url or not isinstance(url, str):
        return DEFAULT_RETURN_TO
    trimmed = url.strip()
    if not trimmed.startswith("/") or trimmed.startswith("//") or "\\" in trimmed:
        return DEFAULT_RETURN_TO
    path = trimmed.split("?")[0]
    for prefix in SAFE_PATH_PREFIXES:
        if path == prefix or path.startswith(prefix + "/"):
            return trimmed
    return DEFAULT_RETURN_TO


def upgrade_or_login(
    db: Session,
    guest_user_id: int | None,
    provider: str,
    social_user_id: str,
) -> tuple[int, bool]:
    """소셜 로그인 처리.
    - 기존 회원: (existing_user_id, False)
    - 신규 가입 (비회원 승격): In-place Upgrade 수행 후 (guest_user_id, True)
    - 그 밖(시작 화면에서 동의한 비회원이 아님): NO_USER. 동의 없이 회원을 만들지 않는다 (정책 P1·P2)
    """
    # 1. 이미 등록된 소셜 계정인지 확인
    row = db.execute(
        text("SELECT user_id, user_type FROM app_user WHERE social_provider = :p AND social_user_id = :sid"),
        {"p": provider, "sid": social_user_id},
    ).first()

    if row:
        # 기존 회원 로그인: 기존 데이터 유지, 비회원 데이터는 합치지 않음
        return row[0], False

    # 2. 신규 가입: 비회원 레코드가 있으면 In-place Upgrade
    if guest_user_id is not None:
        guest_row = db.execute(
            text("SELECT user_id, user_type FROM app_user WHERE user_id = :uid"),
            {"uid": guest_user_id},
        ).first()

        if guest_row and guest_row[1] == "guest":
            try:
                db.execute(
                    text(
                        "UPDATE app_user "
                        "SET user_type = 'member', guest_token = NULL, social_provider = :p, social_user_id = :sid "
                        "WHERE user_id = :uid"
                    ),
                    {"p": provider, "sid": social_user_id, "uid": guest_user_id},
                )
                db.commit()
                return guest_user_id, True
            except IntegrityError:
                # 동시 요청 경쟁 상태: 다른 요청이 먼저 해당 소셜 계정으로 등록된 경우
                db.rollback()
                existing = db.execute(
                    text("SELECT user_id FROM app_user WHERE social_provider = :p AND social_user_id = :sid"),
                    {"p": provider, "sid": social_user_id},
                ).first()
                if existing:
                    return existing[0], False
                raise

    # 3. 시작 화면에서 동의한 비회원이 아니면 새 회원을 만들지 않는다 (개인정보 정책 P1·P2, H-4 검토).
    #    동의 체크 없이 회원을 만들고 terms_agreed_at을 적으면 "간주 동의"가 된다. → NO_USER: 화면은 시작(`/`)으로.
    raise AppError("NO_USER")

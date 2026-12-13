"""인증 및 회원 전환 서비스 (API 명세서 1-1, 2026-12-12 PM 승인).

- 신규 가입 시: In-place Upgrade (기존 app_user 레코드를 member로 승격, user_id 유지).
- 기존 회원 로그인 시: 비회원 데이터를 합치지 않고 기존 회원 계정으로 전환.
- safe_return_to: 오픈 리다이렉트 방지 내부 경로 화이트리스트 검증.
"""

from datetime import datetime, timezone
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.config import TERMS_VERSION

# 안전한 리턴 경로 허용 접두사
SAFE_PATH_PREFIXES = ("/vanity", "/profile", "/analysis", "/search", "/me", "/compare")


def safe_return_to(url: str | None) -> str:
    """오픈 리다이렉트 공격 방지: 내부 상대 경로만 허용한다."""
    if not url or not isinstance(url, str):
        return "/vanity"
    trimmed = url.strip()
    if not trimmed.startswith("/") or trimmed.startswith("//") or "\\" in trimmed:
        return "/vanity"
    path = trimmed.split("?")[0]
    for prefix in SAFE_PATH_PREFIXES:
        if path == prefix or path.startswith(prefix + "/"):
            return trimmed
    return "/vanity"


def upgrade_or_login(
    db: Session,
    guest_user_id: int | None,
    provider: str,
    social_user_id: str,
) -> tuple[int, bool]:
    """소셜 로그인 처리.
    - 기존 회원: (existing_user_id, False)
    - 신규 가입 (비회원 승격): In-place Upgrade 수행 후 (guest_user_id, True)
    - 신규 가입 (비회원 토큰 없음): 새 app_user 생성 후 (new_user_id, True)
    """
    now = datetime.now(timezone.utc).isoformat()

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

    # 3. 비회원 레코드가 없는 순수 신규 회원 가입
    try:
        res = db.execute(
            text(
                "INSERT INTO app_user (user_type, guest_token, social_provider, social_user_id, terms_version, terms_agreed_at, created_at) "
                "VALUES ('member', NULL, :p, :sid, :tv, :now, :now)"
            ),
            {"p": provider, "sid": social_user_id, "tv": TERMS_VERSION, "now": now},
        )
        db.commit()
        return res.lastrowid, True
    except IntegrityError:
        db.rollback()
        existing = db.execute(
            text("SELECT user_id FROM app_user WHERE social_provider = :p AND social_user_id = :sid"),
            {"p": provider, "sid": social_user_id},
        ).first()
        if existing:
            return existing[0], False
        raise

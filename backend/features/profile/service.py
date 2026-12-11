"""profile 기능의 핵심 로직 (공통규칙 3.2). FastAPI 코드와 HTML은 넣지 않는다.

routes.py(JSON API)와 pages.py(화면 주소)가 같은 함수를 쓴다.
"""

import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from backend.common.auth import hash_token
from backend.config import TERMS_VERSION
from backend.features.profile import repository
from backend.features.vanity import service as vanity_service

# 날짜·시각은 한국 시간으로 (API 명세서 2장 "날짜·시각")
KST = timezone(timedelta(hours=9), "KST")


def now_iso() -> str:
    return datetime.now(KST).isoformat(timespec="seconds")


# ── S-00 시작 ──────────────────────────────────────────────

# 시작 화면 체크가 빠졌을 때 문구 (API 명세서 5-1, 화면설계서 8-1)
START_ERRORS = {
    "agree_terms": "정책에 동의해야 시작할 수 있어요",
    "age_confirmed": "만 14세 이상만 이용할 수 있어요",
}


def check_start(agree_terms: bool, age_confirmed: bool) -> dict[str, str]:
    """두 체크가 모두 있는지 본다. 빠진 칸 이름 → 문구. 문제가 없으면 {}."""
    errors: dict[str, str] = {}
    if not agree_terms:
        errors["agree_terms"] = START_ERRORS["agree_terms"]
    if not age_confirmed:
        errors["age_confirmed"] = START_ERRORS["age_confirmed"]
    return errors


def create_guest(db: Session) -> str:
    """정책에 동의한 비회원을 만들고, 쿠키에 넣을 토큰을 돌려준다 (API 명세서 1-1).

    check_start()가 {}일 때만 부른다. 만 14세 확인은 따로 저장하지 않고 동의 기록에 포함된다.
    """
    token = secrets.token_urlsafe(32)  # 추측할 수 없는 임의 문자열
    # DB에는 변환한 값만 저장하고, 원래 토큰은 쿠키로만 보낸다
    repository.insert_guest_user(db, hash_token(token), TERMS_VERSION, now_iso())
    return token


# ── S-00-1 프로필 (API 명세서 4-12 ~ 4-15) ────────────────────

NICKNAME_MAX = 20
OTHER_MAX = 50

# 도움말 문장 (화면설계서 2-3). 읽고 사용자가 직접 고른다. 답에 따라 자동으로 선택하지 않는다.
SENSITIVITY_HELP = "새 화장품을 쓰면 따갑거나 화끈거린 적이 있나요? 세안 후나 날씨가 바뀔 때 쉽게 붉어지나요?"

# 저장할 때 안내 문구. 키는 입력칸 이름 (API 명세서 5-1)
PROFILE_ERRORS = {
    "skin_type": "피부 타입을 골라 주세요",
    "sensitivity": "민감도를 골라 주세요",
    "skin_concerns_agreed": "피부 고민을 저장하려면 동의에 체크해 주세요",
    # 아래 셋은 화면에서 막히는 경우라(글자 수 제한, 정해진 선택지) 거의 보이지 않는다. 🔶 M 문구
    "nickname": f"닉네임은 {NICKNAME_MAX}자까지 쓸 수 있어요",
    "skin_concerns_other": f"직접 입력은 {OTHER_MAX}자까지 쓸 수 있어요",
    "skin_concerns": "선택지에 없는 피부 고민이에요",
}

EMPTY_PROFILE = {
    "nickname": None,
    "skin_type": None,
    "sensitivity": None,
    "skin_concerns_agreed": False,
    "skin_concerns": [],
    "skin_concerns_other": None,
    "updated_at": None,
}


def get_options(db: Session) -> dict:
    """4-15 프로필 선택지. data/seed/profile_options.csv에서 읽는다."""
    options: dict = {"skin_type": [], "sensitivity": [], "skin_concerns": []}
    for field, code, label in repository.select_options(db):
        options[field].append({"code": code, "label": label})
    options["sensitivity_help"] = SENSITIVITY_HELP
    return options


def get_profile(db: Session, user_id: int) -> dict:
    """4-12 프로필. 입력한 적이 없으면 모든 값이 null / [] (오류 아님)."""
    row = repository.select_profile(db, user_id)
    if row is None:
        return dict(EMPTY_PROFILE)
    return {
        "nickname": row["nickname"],
        "skin_type": row["skin_type"],
        "sensitivity": row["sensitivity"],
        "skin_concerns_agreed": row["skin_concerns_agreed_at"] is not None,
        "skin_concerns": row["skin_concerns"],
        "skin_concerns_other": row["skin_concerns_other"],
        "updated_at": row["updated_at"],
    }


def _clean_text(value: str | None) -> str | None:
    """앞뒤 공백을 지우고, 비면 None."""
    if value is None:
        return None
    value = value.strip()
    return value or None


def check_profile(db: Session, data: dict) -> tuple[dict, dict[str, str]]:
    """4-13 저장 전 검사. (정리한 값, 오류) — 오류는 입력칸 이름 → 문구, 문제가 없으면 {}.

    data 키: nickname, skin_type, sensitivity, skin_concerns_agreed(bool), skin_concerns(list), skin_concerns_other
    """
    options = get_options(db)
    codes = {field: {o["code"] for o in options[field]} for field in ("skin_type", "sensitivity", "skin_concerns")}
    errors: dict[str, str] = {}

    nickname = _clean_text(data.get("nickname"))
    if nickname and len(nickname) > NICKNAME_MAX:
        errors["nickname"] = PROFILE_ERRORS["nickname"]

    for field in ("skin_type", "sensitivity"):
        if data.get(field) not in codes[field]:
            errors[field] = PROFILE_ERRORS[field]

    agreed = bool(data.get("skin_concerns_agreed"))
    # 같은 고민을 두 번 보내도 한 번만 (순서는 보낸 순서 유지)
    concerns = list(dict.fromkeys(data.get("skin_concerns") or []))
    if any(code not in codes["skin_concerns"] for code in concerns):
        errors["skin_concerns"] = PROFILE_ERRORS["skin_concerns"]
    if concerns and not agreed:
        errors["skin_concerns_agreed"] = PROFILE_ERRORS["skin_concerns_agreed"]

    other = _clean_text(data.get("skin_concerns_other")) if "other" in concerns else None
    if other and len(other) > OTHER_MAX:
        errors["skin_concerns_other"] = PROFILE_ERRORS["skin_concerns_other"]

    clean = {
        "nickname": nickname,
        "skin_type": data.get("skin_type"),
        "sensitivity": data.get("sensitivity"),
        "skin_concerns_agreed": agreed,
        # 동의하지 않으면 피부 고민은 저장하지 않는다 (화면설계서 2-6-1)
        "skin_concerns": concerns if agreed else [],
        "skin_concerns_other": other if agreed else None,
    }
    return clean, errors


def save_profile(db: Session, user_id: int, clean: dict) -> dict:
    """4-13 저장. check_profile()에서 오류가 없을 때만 부른다. 저장된 프로필(4-12 모양)을 돌려준다."""
    now = now_iso()
    old = repository.select_profile(db, user_id)
    if clean["skin_concerns_agreed"]:
        # 이미 동의했으면 처음 동의한 시각을 그대로 둔다
        agreed_at = (old or {}).get("skin_concerns_agreed_at") or now
    else:
        agreed_at = None  # 동의를 풀면 저장된 피부 고민도 지워진다
    repository.upsert_profile(
        db,
        user_id,
        {
            "nickname": clean["nickname"],
            "skin_type": clean["skin_type"],
            "sensitivity": clean["sensitivity"],
            "skin_concerns_agreed_at": agreed_at,
            "skin_concerns": clean["skin_concerns"],
            "skin_concerns_other": clean["skin_concerns_other"],
            "updated_at": now,
        },
    )
    return get_profile(db, user_id)


def reset_profile(db: Session, user_id: int) -> None:
    """4-14 초기화. 이후 4-12는 모든 값이 null / []."""
    repository.delete_profile(db, user_id)


# ── 4-22 내 정보 전체 지우기 ──────────────────────────────


def delete_me_message(db: Session, user_id: int) -> str:
    """확인 화면 질문 (화면설계서 7-4). 화장대 제품 수는 지금 값으로 넣는다."""
    count = vanity_service.count_products(db, user_id)
    return (
        f"내 정보를 모두 지울까요? 프로필, 화장대 제품 {count}개, 루틴, 분석·비교 기록이 "
        "모두 지워지고 되돌릴 수 없어요."
    )


def delete_me(db: Session, user_id: int) -> None:
    """4-22 사용자와 모든 데이터를 지운다. 되돌릴 수 없다. 쿠키 지우기는 routes·pages가 한다."""
    repository.delete_user(db, user_id)

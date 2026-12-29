"""profile 기능의 핵심 로직 (공통규칙 3.2). FastAPI 코드와 HTML은 넣지 않는다.

routes.py(JSON API)와 pages.py(화면 주소)가 같은 함수를 쓴다.
"""

from datetime import datetime
import secrets

from sqlalchemy.orm import Session

from backend.common.auth import hash_token
from backend.common.clock import KST, now_iso  # 날짜·시각은 한국 시간으로 (API 명세서 2장 "날짜·시각")
from backend.common.errors import AppError
from backend.config import TERMS_VERSION
from backend.features.products import service as products_service
from backend.features.profile import repository
from backend.features.vanity import service as vanity_service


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


def create_guest(db: Session, skin_condition_agreed: bool = False) -> str:
    """정책에 동의한 비회원을 만들고, 쿠키에 넣을 토큰을 돌려준다 (API 명세서 1-1).

    check_start()가 {}일 때만 부른다. 만 14세 확인은 따로 저장하지 않고 동의 기록에 포함된다.
    피부 상태 정보 수집·이용 동의는 선택 동의로 저장된다.
    """
    token = secrets.token_urlsafe(32)  # 추측할 수 없는 임의 문자열
    now = now_iso()
    skin_agreed_at = now if skin_condition_agreed else None
    # DB에는 변환한 값만 저장하고, 원래 토큰은 쿠키로만 보낸다
    repository.insert_guest_user(
        db,
        hash_token(token),
        TERMS_VERSION,
        now,
        skin_condition_agreed=skin_condition_agreed,
        skin_condition_agreed_at=skin_agreed_at,
    )
    return token


def get_skin_condition_consent(db: Session, user_id: int) -> dict:
    """피부 상태 정보 수집·이용 동의 상태 및 시각 조회."""
    return repository.select_skin_condition_consent(db, user_id)


def update_skin_condition_consent(db: Session, user_id: int, agreed: bool) -> dict:
    """피부 상태 정보 수집·이용 동의 상태 갱신."""
    now = now_iso() if agreed else None
    repository.update_skin_condition_consent(db, user_id, agreed, now)
    return repository.select_skin_condition_consent(db, user_id)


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


# ── 다이어리 (아카이브) ─────────────────────────────────


def _populate_selected_products(db: Session, note: dict) -> dict:
    """제품 정보 (id, 이름, 브랜드, 이미지, 최근 내 사용 기록) 및 당일 작성된 제품별 사용 기록 채우기."""
    if not note:
        return note

    user_id = note.get("user_id")
    record_date = note.get("record_date")

    pids = note.get("selected_product_ids") or []
    if pids:
        summaries = products_service.get_summaries(db, pids)
        latest_logs = (
            products_service.get_latest_usage_logs_for_products(db, user_id, pids)
            if user_id
            else {}
        )
        note["selected_products"] = [
            {
                "product_id": s["product_id"],
                "product_name": s["product_name"],
                "clean_name": s.get("clean_name"),
                "brand": s["brand"],
                "image_url": s.get("image_url"),
                "my_latest_usage_log": latest_logs.get(s["product_id"]),
            }
            for s in summaries
        ]
    else:
        note["selected_products"] = []

    if user_id and record_date:
        note["day_usage_logs"] = products_service.get_usage_logs_by_date(db, user_id, record_date)
    else:
        note["day_usage_logs"] = []

    return note


def _validate_diary_input(data: dict) -> None:
    """최소 1개 항목(피부 컨디션, 루틴, 제품, 메모) 입력 여부 검증."""
    conditions = data.get("skin_conditions") or []
    morning = bool(data.get("morning_routine_completed"))
    evening = bool(data.get("evening_routine_completed"))
    products = data.get("selected_product_ids") or []
    memo = (data.get("memo") or "").strip()

    if not (conditions or morning or evening or products or memo):
        raise AppError(
            "INVALID_REQUEST",
            message="최소 1개 이상의 항목(피부 컨디션, 루틴 완료, 사용 제품, 메모)을 입력해주세요.",
        )


def save_diary_record(db: Session, user_id: int, data: dict) -> dict:
    """다이어리 기록 저장 (당일 또는 지정일 UPSERT)."""
    consent = repository.select_skin_condition_consent(db, user_id)
    skin_agreed = consent.get("skin_condition_agreed", False)

    conditions = [str(c).strip() for c in (data.get("skin_conditions") or []) if str(c).strip()]
    if not skin_agreed:
        if conditions:
            morning = bool(data.get("morning_routine_completed"))
            evening = bool(data.get("evening_routine_completed"))
            products = data.get("selected_product_ids") or []
            memo = (data.get("memo") or "").strip()
            if not (morning or evening or products or memo):
                raise AppError(
                    "INVALID_REQUEST",
                    message="피부 상태 정보를 저장하려면 먼저 수집·이용 동의가 필요해요.",
                )
            conditions = []

    clean_data = {**data, "skin_conditions": conditions}
    _validate_diary_input(clean_data)

    record_date = (clean_data.get("record_date") or "").strip()
    if not record_date:
        record_date = datetime.now(KST).strftime("%Y-%m-%d")

    morning = bool(clean_data.get("morning_routine_completed"))
    evening = bool(clean_data.get("evening_routine_completed"))
    products = [int(p) for p in (clean_data.get("selected_product_ids") or [])]
    memo = (clean_data.get("memo") or "").strip()
    now_ts = now_iso()

    note_id = repository.upsert_daily_skin_note(
        db,
        user_id=user_id,
        record_date=record_date,
        skin_conditions=conditions,
        morning_routine_completed=morning,
        evening_routine_completed=evening,
        selected_product_ids=products,
        memo=memo,
        now_ts=now_ts,
    )

    note = repository.select_daily_skin_note_by_id(db, note_id, user_id)
    return _populate_selected_products(db, note)


def get_today_diary_record(db: Session, user_id: int, today_str: str | None = None) -> dict | None:
    """오늘 날짜 다이어리 기록 조회 (없으면 None)."""
    date_str = today_str or datetime.now(KST).strftime("%Y-%m-%d")
    note = repository.select_daily_skin_note_by_date(db, user_id, date_str)
    return _populate_selected_products(db, note) if note else None


def get_diary_record_by_date(db: Session, user_id: int, date_str: str) -> dict | None:
    """특정 날짜 다이어리 기록 조회 (없으면 None)."""
    note = repository.select_daily_skin_note_by_date(db, user_id, date_str)
    return _populate_selected_products(db, note) if note else None


def get_diary_record_by_id(db: Session, user_id: int, note_id: int) -> dict:
    """특정 ID 다이어리 기록 상세 조회 (본인 기록 검증)."""
    note = repository.select_daily_skin_note_by_id(db, note_id, user_id)
    if not note:
        raise AppError("DIARY_NOT_FOUND")
    return _populate_selected_products(db, note)


def update_diary_record_by_id(db: Session, user_id: int, note_id: int, data: dict) -> dict:
    """과거 다이어리 기록 수정 (소유자 확인 필수)."""
    existing = repository.select_daily_skin_note_by_id(db, note_id, user_id)
    if not existing:
        raise AppError("DIARY_NOT_FOUND")

    consent = repository.select_skin_condition_consent(db, user_id)
    skin_agreed = consent.get("skin_condition_agreed", False)

    conditions = [str(c).strip() for c in (data.get("skin_conditions") or []) if str(c).strip()]
    if not skin_agreed:
        if conditions:
            morning = bool(data.get("morning_routine_completed"))
            evening = bool(data.get("evening_routine_completed"))
            products = data.get("selected_product_ids") or []
            memo = (data.get("memo") or "").strip()
            if not (morning or evening or products or memo):
                raise AppError(
                    "INVALID_REQUEST",
                    message="피부 상태 정보를 저장하려면 먼저 수집·이용 동의가 필요해요.",
                )
            conditions = []

    clean_data = {**data, "skin_conditions": conditions}
    _validate_diary_input(clean_data)

    morning = bool(clean_data.get("morning_routine_completed"))
    evening = bool(clean_data.get("evening_routine_completed"))
    products = [int(p) for p in (clean_data.get("selected_product_ids") or [])]
    memo = (clean_data.get("memo") or "").strip()
    now_ts = now_iso()

    success = repository.update_daily_skin_note_by_id(
        db,
        note_id=note_id,
        user_id=user_id,
        skin_conditions=conditions,
        morning_routine_completed=morning,
        evening_routine_completed=evening,
        selected_product_ids=products,
        memo=memo,
        now_ts=now_ts,
    )
    if not success:
        raise AppError("DIARY_NOT_FOUND")

    updated = repository.select_daily_skin_note_by_id(db, note_id, user_id)
    return _populate_selected_products(db, updated)


def delete_diary_record_by_id(db: Session, user_id: int, note_id: int) -> None:
    """다이어리 기록 삭제 (본인 기록 검증)."""
    success = repository.delete_daily_skin_note_by_id(db, note_id, user_id)
    if not success:
        raise AppError("DIARY_NOT_FOUND")


def get_diary_history(
    db: Session, user_id: int, limit: int = 50, offset: int = 0, month: str | None = None
) -> dict:
    """다이어리 과거 기록 목록 조회 (최신순, N+1 방지 일괄 조회 적용)."""
    records = repository.select_daily_skin_notes_history(
        db, user_id, limit=limit, offset=offset, month=month
    )
    populated = _populate_diary_records_batch(db, user_id, records)
    return {"records": populated, "total_count": len(populated)}


def _populate_diary_records_batch(db: Session, user_id: int, records: list[dict]) -> list[dict]:
    """다이어리 목록 조회 시 N+1 쿼리를 방지하기 위해 일괄 조회 후 메모리에서 조립."""
    if not records:
        return []

    all_pids: set[int] = set()
    dates: list[str] = []
    for r in records:
        for pid in (r.get("selected_product_ids") or []):
            try:
                all_pids.add(int(pid))
            except (ValueError, TypeError):
                pass
        d = r.get("record_date")
        if d:
            dates.append(d)

    summaries_map = {
        s["product_id"]: s
        for s in (products_service.get_summaries(db, list(all_pids)) if all_pids else [])
    }
    latest_logs_map = (
        products_service.get_latest_usage_logs_for_products(db, user_id, list(all_pids))
        if all_pids
        else {}
    )
    logs_by_date = (
        products_service.get_usage_logs_by_dates(db, user_id, dates)
        if dates
        else {}
    )

    for r in records:
        pids = r.get("selected_product_ids") or []
        r["selected_products"] = [
            {
                "product_id": s["product_id"],
                "product_name": s["product_name"],
                "clean_name": s.get("clean_name"),
                "brand": s["brand"],
                "image_url": s.get("image_url"),
                "my_latest_usage_log": latest_logs_map.get(s["product_id"]),
            }
            for pid in pids
            if pid in summaries_map
            for s in [summaries_map[pid]]
        ]
        r_date = r.get("record_date")
        r["day_usage_logs"] = logs_by_date.get(r_date, []) if r_date else []

    return records



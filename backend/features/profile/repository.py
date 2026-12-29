"""profile 기능의 DB 읽기·쓰기 (공통규칙 3.2). 규칙 판단은 service.py에서 한다."""

import json

from sqlalchemy import text
from sqlalchemy.orm import Session


def insert_guest_user(
    db: Session,
    token_hash: str,
    terms_version: str,
    agreed_at: str,
    skin_condition_agreed: bool = False,
    skin_condition_agreed_at: str | None = None,
) -> int:
    """비회원 사용자 한 명을 만들고 번호를 돌려준다. 만든 시각 = 동의한 시각.

    `token_hash`는 쿠키 값을 auth.hash_token()으로 바꾼 값이다 (쿠키 값 그대로 저장하지 않음).
    `skin_condition_agreed`는 선택 동의(피부 상태 정보 수집·이용) 여부.
    """
    result = db.execute(
        text(
            "INSERT INTO app_user (user_type, guest_token, terms_version, terms_agreed_at, created_at, "
            "skin_condition_agreed, skin_condition_agreed_at) "
            "VALUES ('guest', :token, :version, :agreed_at, :agreed_at, :skin_agreed, :skin_agreed_at) "
            "RETURNING user_id"
        ),
        {
            "token": token_hash,
            "version": terms_version,
            "agreed_at": agreed_at,
            "skin_agreed": 1 if skin_condition_agreed else 0,
            "skin_agreed_at": skin_condition_agreed_at,
        },
    )
    user_id = result.scalar_one()
    db.commit()
    return user_id


def select_skin_condition_consent(db: Session, user_id: int) -> dict:
    """사용자의 피부 상태 정보 수집·이용 동의 여부 및 동의 시각 조회."""
    row = db.execute(
        text(
            "SELECT skin_condition_agreed, skin_condition_agreed_at "
            "FROM app_user WHERE user_id = :user_id"
        ),
        {"user_id": user_id},
    ).mappings().first()
    if not row:
        return {"skin_condition_agreed": False, "skin_condition_agreed_at": None}
    return {
        "skin_condition_agreed": bool(row["skin_condition_agreed"]),
        "skin_condition_agreed_at": row["skin_condition_agreed_at"],
    }


def update_skin_condition_consent(
    db: Session, user_id: int, skin_condition_agreed: bool, agreed_at: str | None = None
) -> None:
    """사용자의 피부 상태 정보 수집·이용 동의 상태 갱신."""
    db.execute(
        text(
            "UPDATE app_user "
            "SET skin_condition_agreed = :agreed, skin_condition_agreed_at = :agreed_at "
            "WHERE user_id = :user_id"
        ),
        {
            "user_id": user_id,
            "agreed": 1 if skin_condition_agreed else 0,
            "agreed_at": agreed_at if skin_condition_agreed else None,
        },
    )
    db.commit()


def select_options(db: Session) -> list[tuple[str, str, str]]:
    """프로필 선택지 (field, code, label), 화면 순서대로."""
    rows = db.execute(
        text('SELECT field, code, label FROM profile_option ORDER BY field, "order"')
    ).all()
    return [tuple(row) for row in rows]


def select_profile(db: Session, user_id: int) -> dict | None:
    """저장된 프로필 한 줄. 없으면 None."""
    row = db.execute(
        text(
            "SELECT nickname, skin_type, sensitivity, skin_concerns_agreed_at, skin_concerns, "
            "skin_concerns_other, updated_at FROM user_profile WHERE user_id = :user_id"
        ),
        {"user_id": user_id},
    ).mappings().first()
    if row is None:
        return None
    profile = dict(row)
    profile["skin_concerns"] = json.loads(profile["skin_concerns"])
    return profile


def upsert_profile(db: Session, user_id: int, profile: dict) -> None:
    """프로필 저장. 이미 있으면 덮어쓴다 (한 사람에 한 줄)."""
    db.execute(
        text(
            "INSERT INTO user_profile (user_id, nickname, skin_type, sensitivity, skin_concerns_agreed_at, "
            "skin_concerns, skin_concerns_other, updated_at) "
            "VALUES (:user_id, :nickname, :skin_type, :sensitivity, :skin_concerns_agreed_at, "
            ":skin_concerns, :skin_concerns_other, :updated_at) "
            "ON CONFLICT (user_id) DO UPDATE SET "
            "nickname = excluded.nickname, skin_type = excluded.skin_type, "
            "sensitivity = excluded.sensitivity, skin_concerns_agreed_at = excluded.skin_concerns_agreed_at, "
            "skin_concerns = excluded.skin_concerns, skin_concerns_other = excluded.skin_concerns_other, "
            "updated_at = excluded.updated_at"
        ),
        {**profile, "user_id": user_id, "skin_concerns": json.dumps(profile["skin_concerns"])},
    )
    db.commit()


def delete_profile(db: Session, user_id: int) -> None:
    db.execute(text("DELETE FROM user_profile WHERE user_id = :user_id"), {"user_id": user_id})
    db.commit()


def delete_user(db: Session, user_id: int) -> None:
    """사용자 한 명을 지운다. 프로필·화장대·루틴·분석·비교 기록은 표 연결 규칙(ON DELETE CASCADE)으로 함께 지워진다.

    한 번의 저장(commit)으로 처리해서 일부만 지워지는 일이 없다 (API 명세서 4-22).
    """
    db.execute(text("DELETE FROM app_user WHERE user_id = :user_id"), {"user_id": user_id})
    db.commit()


# ── 다이어리 (아카이브) ─────────────────────────────────


def _row_to_diary_dict(row: dict) -> dict:
    d = dict(row)
    d["skin_conditions"] = (
        json.loads(d["skin_conditions"])
        if isinstance(d.get("skin_conditions"), str)
        else (d.get("skin_conditions") or [])
    )
    d["selected_product_ids"] = (
        json.loads(d["selected_product_ids"])
        if isinstance(d.get("selected_product_ids"), str)
        else (d.get("selected_product_ids") or [])
    )
    d["morning_routine_completed"] = bool(d.get("morning_routine_completed"))
    d["evening_routine_completed"] = bool(d.get("evening_routine_completed"))
    return d


def upsert_daily_skin_note(
    db: Session,
    user_id: int,
    record_date: str,
    skin_conditions: list[str],
    morning_routine_completed: bool,
    evening_routine_completed: bool,
    selected_product_ids: list[int],
    memo: str,
    now_ts: str,
) -> int:
    """다이어리 기록 생성 또는 갱신 (당일 1건 보장 UPSERT)."""
    conditions_json = json.dumps(skin_conditions)
    products_json = json.dumps(selected_product_ids)
    result = db.execute(
        text(
            "INSERT INTO daily_skin_notes ("
            "user_id, record_date, skin_conditions, morning_routine_completed, "
            "evening_routine_completed, selected_product_ids, memo, created_at, updated_at"
            ") VALUES ("
            ":user_id, :record_date, :conditions, :morning, :evening, :products, :memo, :now_ts, :now_ts"
            ") ON CONFLICT (user_id, record_date) DO UPDATE SET "
            "skin_conditions = excluded.skin_conditions, "
            "morning_routine_completed = excluded.morning_routine_completed, "
            "evening_routine_completed = excluded.evening_routine_completed, "
            "selected_product_ids = excluded.selected_product_ids, "
            "memo = excluded.memo, "
            "updated_at = excluded.updated_at "
            "RETURNING id"
        ),
        {
            "user_id": user_id,
            "record_date": record_date,
            "conditions": conditions_json,
            "morning": 1 if morning_routine_completed else 0,
            "evening": 1 if evening_routine_completed else 0,
            "products": products_json,
            "memo": memo,
            "now_ts": now_ts,
        },
    )
    note_id = result.scalar_one()
    db.commit()
    return note_id


def select_daily_skin_note_by_date(db: Session, user_id: int, record_date: str) -> dict | None:
    row = db.execute(
        text(
            "SELECT id, user_id, record_date, skin_conditions, morning_routine_completed, "
            "evening_routine_completed, selected_product_ids, memo, created_at, updated_at "
            "FROM daily_skin_notes WHERE user_id = :user_id AND record_date = :record_date"
        ),
        {"user_id": user_id, "record_date": record_date},
    ).mappings().first()
    return _row_to_diary_dict(row) if row else None


def select_daily_skin_note_by_id(db: Session, note_id: int, user_id: int) -> dict | None:
    row = db.execute(
        text(
            "SELECT id, user_id, record_date, skin_conditions, morning_routine_completed, "
            "evening_routine_completed, selected_product_ids, memo, created_at, updated_at "
            "FROM daily_skin_notes WHERE id = :id AND user_id = :user_id"
        ),
        {"id": note_id, "user_id": user_id},
    ).mappings().first()
    return _row_to_diary_dict(row) if row else None


def select_daily_skin_notes_history(
    db: Session, user_id: int, limit: int = 50, offset: int = 0, month: str | None = None
) -> list[dict]:
    query = (
        "SELECT id, user_id, record_date, skin_conditions, morning_routine_completed, "
        "evening_routine_completed, selected_product_ids, memo, created_at, updated_at "
        "FROM daily_skin_notes WHERE user_id = :user_id "
    )
    params = {"user_id": user_id, "limit": limit, "offset": offset}
    if month:
        query += "AND record_date LIKE :month_prefix "
        params["month_prefix"] = f"{month}%"
    query += "ORDER BY record_date DESC LIMIT :limit OFFSET :offset"
    rows = db.execute(text(query), params).mappings().all()
    return [_row_to_diary_dict(r) for r in rows]


def update_daily_skin_note_by_id(
    db: Session,
    note_id: int,
    user_id: int,
    skin_conditions: list[str],
    morning_routine_completed: bool,
    evening_routine_completed: bool,
    selected_product_ids: list[int],
    memo: str,
    now_ts: str,
) -> bool:
    res = db.execute(
        text(
            "UPDATE daily_skin_notes SET "
            "skin_conditions = :conditions, "
            "morning_routine_completed = :morning, "
            "evening_routine_completed = :evening, "
            "selected_product_ids = :products, "
            "memo = :memo, "
            "updated_at = :now_ts "
            "WHERE id = :id AND user_id = :user_id"
        ),
        {
            "id": note_id,
            "user_id": user_id,
            "conditions": json.dumps(skin_conditions),
            "morning": 1 if morning_routine_completed else 0,
            "evening": 1 if evening_routine_completed else 0,
            "products": json.dumps(selected_product_ids),
            "memo": memo,
            "now_ts": now_ts,
        },
    )
    db.commit()
    return res.rowcount > 0


def delete_daily_skin_note_by_id(db: Session, note_id: int, user_id: int) -> bool:
    res = db.execute(
        text("DELETE FROM daily_skin_notes WHERE id = :id AND user_id = :user_id"),
        {"id": note_id, "user_id": user_id},
    )
    db.commit()
    return res.rowcount > 0


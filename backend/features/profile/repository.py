"""profile 기능의 DB 읽기·쓰기 (공통규칙 3.2). 규칙 판단은 service.py에서 한다."""

import json

from sqlalchemy import text
from sqlalchemy.orm import Session


def insert_guest_user(db: Session, token_hash: str, terms_version: str, agreed_at: str) -> int:
    """비회원 사용자 한 명을 만들고 번호를 돌려준다. 만든 시각 = 동의한 시각.

    `token_hash`는 쿠키 값을 auth.hash_token()으로 바꾼 값이다 (쿠키 값 그대로 저장하지 않음).
    """
    result = db.execute(
        text(
            "INSERT INTO app_user (user_type, guest_token, terms_version, terms_agreed_at, created_at) "
            "VALUES ('guest', :token, :version, :agreed_at, :agreed_at) RETURNING user_id"
        ),
        {"token": token_hash, "version": terms_version, "agreed_at": agreed_at},
    )
    user_id = result.scalar_one()
    db.commit()
    return user_id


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

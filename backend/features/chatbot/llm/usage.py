"""Gemini 사용량 제한 (명세서 §5.4 v2.0): 1인 분당 10질문, 하루 전체 Gemini 호출 2,000회.

Vercel은 요청마다 다른 서버가 받을 수 있어 메모리 대신 DB 표 chat_usage_counter에 센다.
사용자 칸에는 사용자 번호 대신 되돌릴 수 없는 짧은 해시만 넣는다. 넘으면 False → 템플릿 답.
"""

import hashlib
import os
from datetime import datetime, timedelta, timezone

from sqlalchemy import text
from sqlalchemy.orm import Session

KST = timezone(timedelta(hours=9))


def per_user_per_minute() -> int:
    return int(os.getenv("EVE_USER_PER_MINUTE", "10"))


def daily_limit() -> int:
    return int(os.getenv("LLM_DAILY_LIMIT", "2000"))


def _user_key(user_id: int | None) -> str:
    salt = os.getenv("SESSION_SECRET", "eve")
    return hashlib.sha256(f"{salt}:{user_id}".encode()).hexdigest()[:16]


def _bump(db: Session, bucket: str, expires_at: str, amount: int) -> int:
    db.execute(text("INSERT INTO chat_usage_counter (bucket, calls, expires_at) VALUES (:b, :n, :e)"
                    " ON CONFLICT (bucket) DO UPDATE SET calls = chat_usage_counter.calls + :n"),
               {"b": bucket, "n": amount, "e": expires_at})
    return db.execute(text("SELECT calls FROM chat_usage_counter WHERE bucket = :b"), {"b": bucket}).scalar_one()


def allow_question(db: Session, user_id: int | None, now: datetime | None = None) -> bool:
    """이번 질문에 Gemini를 써도 되는지. 1인 분당 질문 수를 센다."""
    now = now or datetime.now(KST)
    try:
        db.execute(text("DELETE FROM chat_usage_counter WHERE expires_at < :now"), {"now": now.isoformat()})
        minute = now.strftime("%Y%m%d%H%M")
        n = _bump(db, f"u:{_user_key(user_id)}:{minute}", (now + timedelta(minutes=2)).isoformat(), 1)
        db.commit()
        return n <= per_user_per_minute() and daily_used(db, now) < daily_limit()
    except Exception:  # noqa: BLE001 — 표가 없거나 DB 오류면 Gemini를 쓰지 않음(안전 쪽)
        db.rollback()
        return False


def daily_used(db: Session, now: datetime | None = None) -> int:
    now = now or datetime.now(KST)
    return db.execute(text("SELECT COALESCE(SUM(calls), 0) FROM chat_usage_counter WHERE bucket = :b"),
                      {"b": f"d:{now.strftime('%Y-%m-%d')}"}).scalar_one()


def count_call(db: Session, now: datetime | None = None) -> bool:
    """Gemini를 한 번 부르기 직전에 하루 호출 수를 1 올린다. 상한을 넘었으면 False."""
    now = now or datetime.now(KST)
    try:
        n = _bump(db, f"d:{now.strftime('%Y-%m-%d')}", (now + timedelta(days=2)).isoformat(), 1)
        db.commit()
        return n <= daily_limit()
    except Exception:  # noqa: BLE001
        db.rollback()
        return False

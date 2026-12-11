"""시각 (공통규칙: 한국 시간 +09:00). 여러 기능이 같이 쓴다."""

from datetime import datetime, timedelta, timezone

# Windows에서 tzdata 없이도 되도록 고정 +9시간으로 둔다.
KST = timezone(timedelta(hours=9), "KST")


def now_iso() -> str:
    """지금 한국 시각, 예: 2026-12-11T14:30:00+09:00"""
    return datetime.now(KST).isoformat(timespec="seconds")

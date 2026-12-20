"""실제 제품 데이터(로컬 beauty_archive.db 또는 ENV_FILE의 DB)가 있어야 하는 이브 테스트용.

CI에는 실제 데이터가 없어서 이 테스트들은 건너뛰어요. 로컬에서는 시연 8개 제품 숫자를 그대로 확인해요.
"""

import pytest
from sqlalchemy import text

from backend.common.db import SessionLocal


def _has_demo_products() -> bool:
    db = SessionLocal()
    try:
        return db.execute(text("SELECT COUNT(*) FROM product WHERE product_id IN (1095, 1775)")).scalar_one() == 2
    except Exception:  # noqa: BLE001 — 표가 없으면 데이터 없음
        return False
    finally:
        db.close()


requires_real_db = pytest.mark.skipif(not _has_demo_products(), reason="실제 제품 데이터(시연 1095·1775)가 없어요 (CI)")

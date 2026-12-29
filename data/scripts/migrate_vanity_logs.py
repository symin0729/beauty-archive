"""v2 D5: user_vanity_product에 기존 저장된 평점(rating)과 메모(user_notes)를
product_usage_log의 첫 번째 사용 기록으로 1회 이관하는 스크립트.

실행: python data/scripts/migrate_vanity_logs.py [--user-id USER_ID]
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.common.db import SessionLocal
from backend.features.products.repository import migrate_vanity_ratings_to_usage_logs


def main() -> None:
    parser = argparse.ArgumentParser(description="화장대 평점/메모를 제품 사용 기록으로 이관")
    parser.add_argument("--user-id", type=int, default=None, help="특정 user_id만 이관 (생략 시 전체)")
    args = parser.parse_args()

    print(f"화장대 평가 데이터 이관 시작... (user_id={args.user_id or 'ALL'})")
    db = SessionLocal()
    try:
        count = migrate_vanity_ratings_to_usage_logs(db, user_id=args.user_id)
        print(f"✅ 이관 완료: 총 {count}건의 사용 기록(product_usage_log)이 생성되었습니다.")
    finally:
        db.close()


if __name__ == "__main__":
    main()

"""vanity 기능의 DB 읽기·쓰기 (공통규칙 3.2). 규칙 판단은 service.py에서 한다."""

from sqlalchemy import text
from sqlalchemy.orm import Session


def count_products(db: Session, user_id: int) -> int:
    """내 화장대에 있는 제품 수."""
    return db.execute(
        text("SELECT COUNT(*) FROM user_vanity_product WHERE user_id = :user_id"),
        {"user_id": user_id},
    ).scalar_one()

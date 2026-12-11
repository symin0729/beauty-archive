"""vanity 기능의 핵심 로직 (공통규칙 3.2). 다른 기능은 화장대 DB를 직접 읽지 않고 이 파일 함수만 부른다."""

from sqlalchemy.orm import Session

from backend.features.vanity import repository


def count_products(db: Session, user_id: int) -> int:
    """내 화장대 제품 수 (4-3 `vanity_count`와 같은 값)."""
    return repository.count_products(db, user_id)

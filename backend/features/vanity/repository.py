"""vanity 기능의 DB 읽기·쓰기 (공통규칙 3.2). 규칙 판단은 service.py에서 한다.

쓰기 함수는 commit하지 않는다. 여러 개를 한 번에 저장하도록 service.py가 마지막에 commit한다.
"""

from sqlalchemy import text
from sqlalchemy.orm import Session


def count_products(db: Session, user_id: int) -> int:
    """내 화장대에 있는 제품 수."""
    return db.execute(
        text("SELECT COUNT(*) FROM user_vanity_product WHERE user_id = :user_id"),
        {"user_id": user_id},
    ).scalar_one()


def select_product_ids(db: Session, user_id: int) -> list[int]:
    """내 화장대 제품 번호 (넣은 순서)."""
    rows = db.execute(
        text("SELECT product_id FROM user_vanity_product WHERE user_id = :user_id ORDER BY added_at, product_id"),
        {"user_id": user_id},
    ).all()
    return [r[0] for r in rows]


def select_vanity(db: Session, user_id: int) -> list[dict]:
    """화장대 제품 (product_id, added_at 및 메타데이터), 최근 추가 순."""
    rows = db.execute(
        text(
            "SELECT product_id, added_at, opened_at, expiration_date, rating, user_notes, season, is_stored "
            "FROM user_vanity_product WHERE user_id = :user_id "
            "ORDER BY added_at DESC, product_id DESC"
        ),
        {"user_id": user_id},
    ).mappings().all()
    return [dict(r) for r in rows]


def select_vanity_product(db: Session, user_id: int, product_id: int) -> dict | None:
    """화장대 단일 제품 메타데이터."""
    row = db.execute(
        text(
            "SELECT product_id, added_at, opened_at, expiration_date, rating, user_notes, season, is_stored "
            "FROM user_vanity_product WHERE user_id = :user_id AND product_id = :product_id"
        ),
        {"user_id": user_id, "product_id": product_id},
    ).mappings().first()
    return dict(row) if row else None


def update_vanity_product(
    db: Session,
    user_id: int,
    product_id: int,
    opened_at: str | None = None,
    expiration_date: str | None = None,
    rating: int | None = None,
    user_notes: str | None = None,
    season: str | None = None,
    is_stored: int = 0,
) -> None:
    """화장대 제품의 사용 메모, 별점, 개봉일, 유통기한, 계절, 보관 상태 업데이트."""
    db.execute(
        text(
            "UPDATE user_vanity_product SET "
            "opened_at = :opened_at, expiration_date = :expiration_date, rating = :rating, "
            "user_notes = :user_notes, season = :season, is_stored = :is_stored "
            "WHERE user_id = :user_id AND product_id = :product_id"
        ),
        {
            "user_id": user_id,
            "product_id": product_id,
            "opened_at": opened_at,
            "expiration_date": expiration_date,
            "rating": rating,
            "user_notes": user_notes,
            "season": season,
            "is_stored": is_stored,
        },
    )


def select_routine_items(db: Session, user_id: int) -> list[dict]:
    rows = db.execute(
        text("SELECT routine_type, category, product_id FROM user_routine_item WHERE user_id = :user_id"),
        {"user_id": user_id},
    ).mappings().all()
    return [dict(r) for r in rows]


def insert_vanity(db: Session, user_id: int, product_id: int, added_at: str) -> None:
    db.execute(
        text("INSERT INTO user_vanity_product (user_id, product_id, added_at) VALUES (:u, :p, :t)"),
        {"u": user_id, "p": product_id, "t": added_at},
    )


def put_routine_item(db: Session, user_id: int, routine_type: str, category: str, product_id: int, added_at: str, replace: bool = False) -> None:
    """그 단계에 제품을 넣는다. replace=True이면 기존 단계 제품을 교체하고, 기본(False)이면 한 단계 내 복수 제품으로 추가한다."""
    if replace:
        db.execute(
            text("DELETE FROM user_routine_item WHERE user_id = :u AND routine_type = :r AND category = :c"),
            {"u": user_id, "r": routine_type, "c": category},
        )
    # 중복 삽입 방지
    existing = db.execute(
        text("SELECT 1 FROM user_routine_item WHERE user_id = :u AND routine_type = :r AND category = :c AND product_id = :p"),
        {"u": user_id, "r": routine_type, "c": category, "p": product_id},
    ).first()
    if not existing:
        db.execute(
            text(
                "INSERT INTO user_routine_item (user_id, routine_type, category, product_id, added_at) "
                "VALUES (:u, :r, :c, :p, :t)"
            ),
            {"u": user_id, "r": routine_type, "c": category, "p": product_id, "t": added_at},
        )


def delete_routine_item(db: Session, user_id: int, routine_type: str, product_id: int) -> int:
    return db.execute(
        text("DELETE FROM user_routine_item WHERE user_id = :u AND routine_type = :r AND product_id = :p"),
        {"u": user_id, "r": routine_type, "p": product_id},
    ).rowcount


def delete_vanity(db: Session, user_id: int, product_ids: list[int]) -> None:
    """화장대에서 지운다. 루틴에서도 함께 빠진다 (외래키 ON DELETE CASCADE)."""
    for pid in product_ids:
        db.execute(
            text("DELETE FROM user_routine_item WHERE user_id = :u AND product_id = :p"), {"u": user_id, "p": pid}
        )
        db.execute(
            text("DELETE FROM user_vanity_product WHERE user_id = :u AND product_id = :p"), {"u": user_id, "p": pid}
        )

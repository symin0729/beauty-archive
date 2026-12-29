"""v2 D5 화장대 평점/메모 -> 사용 기록 이관 단위 테스트."""

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.common.db import SessionLocal
from backend.features.products.repository import (
    migrate_vanity_ratings_to_usage_logs,
    find_usage_logs_by_user_and_product,
)


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def _ensure_user(db: Session, user_id: int):
    row = db.execute(text("SELECT user_id FROM app_user WHERE user_id = :uid"), {"uid": user_id}).fetchone()
    if not row:
        db.execute(text("""
            INSERT INTO app_user (user_id, user_type, guest_token, terms_version, terms_agreed_at, created_at)
            VALUES (:uid, 'guest', :token, 'v1.1', '2026-12-29T10:00:00+09:00', '2026-12-29T10:00:00+09:00')
        """), {"uid": user_id, "token": f"token_{user_id}"})
        db.commit()


def _ensure_product(db: Session, product_id: int):
    row = db.execute(text("SELECT product_id FROM product WHERE product_id = :pid"), {"pid": product_id}).fetchone()
    if not row:
        db.execute(text("""
            INSERT INTO product (product_id, goods_no, product_name, brand, category, volume, price, functional_check_status, verification_status)
            VALUES (:pid, :goods_no, :name, :brand, 'cream', '50ml', 25000, 'not_registered', 'verified')
        """), {"pid": product_id, "goods_no": f"G_{product_id}", "name": f"테스트 크림 {product_id}", "brand": "테스트브랜드"})
        db.commit()


def test_migrate_vanity_ratings_success(db: Session):
    u_id = 991
    p_id1 = 9901
    p_id2 = 9902
    _ensure_user(db, u_id)
    _ensure_product(db, p_id1)
    _ensure_product(db, p_id2)

    # 이전 데이터 정리
    db.execute(text("DELETE FROM product_usage_log WHERE user_id = :uid"), {"uid": u_id})
    db.execute(text("DELETE FROM user_vanity_product WHERE user_id = :uid"), {"uid": u_id})
    db.commit()

    # 화장대에 2개 제품 추가: 하나는 평점 5점+메모, 하나는 평점/메모 없음
    db.execute(text("""
        INSERT INTO user_vanity_product (
            user_id, product_id, added_at, opened_at, rating, user_notes, season
        ) VALUES (
            :uid, :pid1, '2026-05-10T12:00:00+09:00', '2026-05-12', 5, '촉촉하고 만족스러움', 'spring'
        )
    """), {"uid": u_id, "pid1": p_id1})

    db.execute(text("""
        INSERT INTO user_vanity_product (
            user_id, product_id, added_at, opened_at, rating, user_notes, season
        ) VALUES (
            :uid, :pid2, '2026-06-01T12:00:00+09:00', NULL, NULL, NULL, NULL
        )
    """), {"uid": u_id, "pid2": p_id2})
    db.commit()

    # 마이그레이션 실행
    migrated = migrate_vanity_ratings_to_usage_logs(db, user_id=u_id)
    assert migrated == 1

    # p_id1에 대한 사용 기록이 생겼는지 확인
    logs = find_usage_logs_by_user_and_product(db, user_id=u_id, product_id=p_id1)
    assert len(logs) == 1
    log = logs[0]
    assert log["rating"] == 5
    assert log["repurchase_intent"] == "yes"
    assert log["recorded_date"] == "2026-05-12"
    assert log["season"] == "spring"
    assert log["memo"] == "촉촉하고 만족스러움"

    # p_id2는 평점/메모가 없으므로 기록이 생기지 않음
    logs2 = find_usage_logs_by_user_and_product(db, user_id=u_id, product_id=p_id2)
    assert len(logs2) == 0

    # 다시 실행해도 중복 생성되지 않음 (멱등성)
    migrated_again = migrate_vanity_ratings_to_usage_logs(db, user_id=u_id)
    assert migrated_again == 0

    # 정리
    db.execute(text("DELETE FROM product_usage_log WHERE user_id = :uid"), {"uid": u_id})
    db.execute(text("DELETE FROM user_vanity_product WHERE user_id = :uid"), {"uid": u_id})
    db.commit()


def test_migrate_vanity_ratings_user_filter(db: Session):
    u_id1 = 993
    u_id2 = 994
    p_id = 9903
    _ensure_user(db, u_id1)
    _ensure_user(db, u_id2)
    _ensure_product(db, p_id)

    db.execute(text("DELETE FROM product_usage_log WHERE user_id IN (:u1, :u2)"), {"u1": u_id1, "u2": u_id2})
    db.execute(text("DELETE FROM user_vanity_product WHERE user_id IN (:u1, :u2)"), {"u1": u_id1, "u2": u_id2})
    db.commit()

    # 두 사용자 모두 화장대에 평점 등록
    db.execute(text("""
        INSERT INTO user_vanity_product (user_id, product_id, added_at, rating, user_notes)
        VALUES (:uid, :pid, '2026-07-01T12:00:00+09:00', 4, '굿')
    """), {"uid": u_id1, "pid": p_id})

    db.execute(text("""
        INSERT INTO user_vanity_product (user_id, product_id, added_at, rating, user_notes)
        VALUES (:uid, :pid, '2026-07-02T12:00:00+09:00', 2, '별로')
    """), {"uid": u_id2, "pid": p_id})
    db.commit()

    # u_id1만 마이그레이션 실행
    migrated = migrate_vanity_ratings_to_usage_logs(db, user_id=u_id1)
    assert migrated == 1

    # u_id1은 생성되고 u_id2는 아직 안 생겼어야 함
    assert len(find_usage_logs_by_user_and_product(db, user_id=u_id1, product_id=p_id)) == 1
    assert len(find_usage_logs_by_user_and_product(db, user_id=u_id2, product_id=p_id)) == 0

    # 전체 마이그레이션 실행 시 남은 u_id2가 이관됨
    migrated_all = migrate_vanity_ratings_to_usage_logs(db)
    assert migrated_all >= 1
    assert len(find_usage_logs_by_user_and_product(db, user_id=u_id2, product_id=p_id)) == 1

    # 정리
    db.execute(text("DELETE FROM product_usage_log WHERE user_id IN (:u1, :u2)"), {"u1": u_id1, "u2": u_id2})
    db.execute(text("DELETE FROM user_vanity_product WHERE user_id IN (:u1, :u2)"), {"u1": u_id1, "u2": u_id2})
    db.commit()

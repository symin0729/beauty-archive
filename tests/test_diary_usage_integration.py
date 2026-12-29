"""뷰티 다이어리(아카이브)와 v2 제품별 사용 기록 연계 통합 테스트."""

import pytest
from sqlalchemy import text


@pytest.fixture
def test_product(db_session):
    """테스트용 제품 준비."""
    with db_session() as db:
        db.execute(text("""
            INSERT INTO product (product_id, goods_no, product_name, clean_name, brand, category, volume, price, functional_check_status, verification_status)
            VALUES (9801, 'G_9801', '연계 테스트 크림 9801', '테스트 크림 9801', '아카이브브랜드', 'lotion/cream', '50ml', 25000, 'not_registered', 'verified')
        """))
        db.commit()


def test_diary_selected_product_with_latest_usage_log(guest_client, test_product):
    """다이어리에서 선택한 제품에 대해 최근 내 평가(my_latest_usage_log)가 올바르게 연동되는지 검증."""
    p_id = 9801

    # 1. 제품에 대한 사용 기록 먼저 등록
    log_payload = {
        "rating": 5,
        "repurchase_intent": "yes",
        "feel_tags": ["촉촉해요", "흡수가 빨라요"],
        "recorded_date": "2026-12-29",
        "season": "winter",
        "memo": "인생 크림 발견!"
    }
    log_resp = guest_client.post(f"/api/products/{p_id}/usage-logs", json=log_payload)
    assert log_resp.status_code == 201

    # 2. 다이어리 기록 생성 (해당 제품 선택)
    diary_payload = {
        "record_date": "2026-12-29",
        "skin_conditions": ["calm"],
        "morning_routine_completed": True,
        "selected_product_ids": [p_id],
        "memo": "오늘 피부 컨디션 최고."
    }
    diary_resp = guest_client.post("/api/diary", json=diary_payload)
    assert diary_resp.status_code == 200
    d_data = diary_resp.json()

    # 3. selected_products에 my_latest_usage_log 정보 포함 확인
    assert len(d_data["selected_products"]) == 1
    prod_info = d_data["selected_products"][0]
    assert prod_info["product_id"] == p_id
    assert prod_info["brand"] == "아카이브브랜드"
    assert prod_info["my_latest_usage_log"] is not None
    assert prod_info["my_latest_usage_log"]["rating"] == 5
    assert prod_info["my_latest_usage_log"]["repurchase_intent"] == "yes"
    assert "촉촉해요" in prod_info["my_latest_usage_log"]["feel_tags"]

    # 4. 당일 작성된 제품별 사용 기록(day_usage_logs) 연동 확인
    assert len(d_data["day_usage_logs"]) >= 1
    day_log = next(item for item in d_data["day_usage_logs"] if item["product_id"] == p_id)
    assert day_log["rating"] == 5
    assert day_log["repurchase_intent"] == "yes"
    assert day_log["memo"] == "인생 크림 발견!"


def test_diary_day_usage_logs_when_no_product_selected(guest_client, test_product):
    """제품을 선택하지 않은 다이어리에서도 당일 작성된 제품 사용 기록이 day_usage_logs에 조회되는지 검증."""
    p_id = 9801

    # 1. 2026-12-28 일자로 제품 사용 기록 등록
    log_payload = {
        "rating": 3,
        "repurchase_intent": "maybe",
        "feel_tags": ["무난해요"],
        "recorded_date": "2026-12-28",
        "season": "winter",
        "memo": "평범한 보습감"
    }
    log_resp = guest_client.post(f"/api/products/{p_id}/usage-logs", json=log_payload)
    assert log_resp.status_code == 201

    # 2. 2026-12-28 일자로 다이어리 생성 (selected_product_ids는 비어 있음)
    diary_payload = {
        "record_date": "2026-12-28",
        "skin_conditions": ["dry"],
        "morning_routine_completed": False,
        "selected_product_ids": [],
        "memo": "건조했던 하루"
    }
    resp = guest_client.post("/api/diary", json=diary_payload)
    assert resp.status_code == 200
    data = resp.json()

    assert data["selected_products"] == []
    assert len(data["day_usage_logs"]) >= 1
    target = next(item for item in data["day_usage_logs"] if item["product_id"] == p_id)
    assert target["rating"] == 3
    assert target["repurchase_intent"] == "maybe"


def test_diary_history_batch_population(guest_client, test_product):
    """다이어리 히스토리 일괄 조회 시 N+1 쿼리 방지 배치 로딩이 정상 동작하는지 검증."""
    p_id = 9801

    # 제품 사용 기록 등록 (2026-12-20)
    guest_client.post(f"/api/products/{p_id}/usage-logs", json={
        "rating": 4,
        "repurchase_intent": "yes",
        "feel_tags": ["촉촉해요"],
        "recorded_date": "2026-12-20",
        "season": "winter",
        "memo": "히스토리 테스트"
    })

    # 다이어리 기록 2개 등록 (2026-12-20, 2026-12-21)
    guest_client.post("/api/diary", json={
        "record_date": "2026-12-20",
        "skin_conditions": ["calm"],
        "selected_product_ids": [p_id],
        "memo": "12월 20일 기록"
    })
    guest_client.post("/api/diary", json={
        "record_date": "2026-12-21",
        "skin_conditions": ["dry"],
        "selected_product_ids": [],
        "memo": "12월 21일 기록"
    })

    # 히스토리 조회
    resp = guest_client.get("/api/diary/history")
    assert resp.status_code == 200
    data = resp.json()
    records = data["records"]
    assert len(records) >= 2

    rec_20 = next(r for r in records if r["record_date"] == "2026-12-20")
    assert len(rec_20["selected_products"]) == 1
    assert rec_20["selected_products"][0]["product_id"] == p_id
    assert rec_20["selected_products"][0]["my_latest_usage_log"]["rating"] == 4
    assert len(rec_20["day_usage_logs"]) >= 1

    rec_21 = next(r for r in records if r["record_date"] == "2026-12-21")
    assert rec_21["selected_products"] == []
    assert rec_21["day_usage_logs"] == []


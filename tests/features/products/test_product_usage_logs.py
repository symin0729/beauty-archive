"""v2 V1: 제품별 사용 기록 API 단위 및 통합 테스트 (planning/12_v2-mvp-scope.md V1)."""

import pytest
from sqlalchemy import text


@pytest.fixture
def product(db_session):
    """테스트용 제품 1개 준비."""
    with db_session() as db:
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, functional_check_status, verification_status) "
            "VALUES (101, 'G101', '시카 진정 크림', '더마랩', 'lotion/cream', 'not_registered', 'verified')"
        ))
        db.commit()


def test_create_usage_log_minimal(guest_client, product):
    """필수 값만으로 기록 생성 (별점, 다시 살 생각). 계절 자동 산출."""
    resp = guest_client.post(
        "/api/products/101/usage-logs",
        json={
            "rating": 5,
            "repurchase_intent": "yes",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["product_id"] == 101
    assert data["rating"] == 5
    assert data["repurchase_intent"] == "yes"
    assert data["feel_tags"] == []
    assert data["memo"] == ""
    assert data["season"] in ("spring", "summer", "autumn", "winter")
    assert "recorded_date" in data


def test_create_usage_log_full(guest_client, product):
    """모든 필드(태그, 과거 날짜, 계절, 메모) 지정 저장."""
    resp = guest_client.post(
        "/api/products/101/usage-logs",
        json={
            "rating": 3,
            "repurchase_intent": "maybe",
            "feel_tags": ["촉촉해요", "번들거려요"],
            "recorded_date": "2026-07-20",
            "season": "summer",
            "memo": "여름에는 T존이 살짝 번들거려요.",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["rating"] == 3
    assert data["repurchase_intent"] == "maybe"
    assert data["feel_tags"] == ["촉촉해요", "번들거려요"]
    assert data["recorded_date"] == "2026-07-20"
    assert data["season"] == "summer"
    assert data["memo"] == "여름에는 T존이 살짝 번들거려요."


def test_usage_logs_accumulate_and_list_latest_first(guest_client, product):
    """같은 제품에 두 번 기록하면 둘 다 남고 최신순으로 조회된다 (V1 완료 기준)."""
    # 1차 기록: 과거 (2026-05-10)
    guest_client.post(
        "/api/products/101/usage-logs",
        json={
            "rating": 2,
            "repurchase_intent": "no",
            "recorded_date": "2026-05-10",
            "season": "spring",
            "memo": "봄에는 건조했어요.",
        },
    )
    # 2차 기록: 최근 (2026-11-15)
    guest_client.post(
        "/api/products/101/usage-logs",
        json={
            "rating": 4,
            "repurchase_intent": "yes",
            "recorded_date": "2026-11-15",
            "season": "autumn",
            "memo": "가을에 다시 써보니 괜찮네요.",
        },
    )

    resp = guest_client.get("/api/products/101/usage-logs")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2
    # 최신 기록이 첫 번째
    assert data["items"][0]["recorded_date"] == "2026-11-15"
    assert data["items"][0]["rating"] == 4
    assert data["items"][1]["recorded_date"] == "2026-05-10"
    assert data["items"][1]["rating"] == 2
    # 요약값
    assert data["latest_rating"] == 4
    assert data["latest_repurchase_intent"] == "yes"


def test_create_usage_log_validation_errors(guest_client, product):
    """별점 범위, 다시 살 생각 유효성 검사 및 존재하지 않는 제품 예외."""
    # 별점 초과 (6점)
    r1 = guest_client.post("/api/products/101/usage-logs", json={"rating": 6, "repurchase_intent": "yes"})
    assert r1.status_code == 422
    assert r1.json()["error"]["code"] == "INVALID_REQUEST"

    # 별점 미달 (0점)
    r2 = guest_client.post("/api/products/101/usage-logs", json={"rating": 0, "repurchase_intent": "yes"})
    assert r2.status_code == 422
    assert r2.json()["error"]["code"] == "INVALID_REQUEST"

    # 다시 살 생각 값 오류
    r3 = guest_client.post("/api/products/101/usage-logs", json={"rating": 3, "repurchase_intent": "unknown"})
    assert r3.status_code == 422
    assert r3.json()["error"]["code"] == "INVALID_REQUEST"

    # 존재하지 않는 제품
    r4 = guest_client.post("/api/products/99999/usage-logs", json={"rating": 4, "repurchase_intent": "yes"})
    assert r4.status_code == 404
    assert r4.json()["error"]["code"] == "PRODUCT_NOT_FOUND"


def test_delete_usage_log(guest_client, product):
    """내가 등록한 사용 기록 삭제 (V3)."""
    post_res = guest_client.post("/api/products/101/usage-logs", json={"rating": 4, "repurchase_intent": "yes"})
    log_id = post_res.json()["log_id"]

    # 삭제
    del_res = guest_client.delete(f"/api/products/101/usage-logs/{log_id}")
    assert del_res.status_code == 200
    assert del_res.json() == {"ok": True}

    # 다시 삭제 시 404
    del_res2 = guest_client.delete(f"/api/products/101/usage-logs/{log_id}")
    assert del_res2.status_code == 404
    assert del_res2.json()["error"]["code"] == "USAGE_LOG_NOT_FOUND"

    # 조회 시 비어있음
    list_res = guest_client.get("/api/products/101/usage-logs")
    assert list_res.json()["total"] == 0


def test_get_usage_logs_unauthenticated(client, product):
    """비로그인 사용자는 에러 없이 빈 목록 반환."""
    resp = client.get("/api/products/101/usage-logs")
    assert resp.status_code == 200
    assert resp.json()["items"] == []
    assert resp.json()["total"] == 0


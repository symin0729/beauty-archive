"""v2 V2 다 쓴 제품 기록 남기기 ("다 썼어요" 상태 관리 및 사용 기록 보존) 테스트."""

import pytest
from sqlalchemy import text


@pytest.fixture
def vanity_products(db_session):
    with db_session() as db:
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, functional_check_status) VALUES "
            "(10, 'G10', '보습 토너', '라네즈', 'toner', 'unconfirmed'), "
            "(20, 'G20', '시카 세럼', '닥터지', 'ampoule', 'unconfirmed'), "
            "(30, 'G30', '수분 크림', '피지오겔', 'lotion/cream', 'unconfirmed')"
        ))
        db.commit()


def test_finish_product_flow(guest_client, vanity_products):
    """제품을 '다 썼어요' 처리하면 활성 화장대와 루틴에서 제외되고 finished_items에 포함돼요."""
    # 1. 화장대 추가 및 아침/저녁 루틴 등록
    res = guest_client.post("/api/vanity", json={"product_id": 10, "routine_types": ["day", "night"]})
    assert res.status_code == 201

    vanity = guest_client.get("/api/vanity").json()
    assert vanity["vanity_count"] == 1
    assert len(vanity["owned_items"]) == 1
    assert vanity["owned_items"][0]["status_code"] == "in_use"
    assert vanity["finished_count"] == 0
    assert vanity["routines"][0]["steps"][1]["product"]["product_id"] == 10

    # 2. 다 썼어요 처리 (POST)
    finish_res = guest_client.post("/api/vanity/products/10/finish")
    assert finish_res.status_code == 200
    finish_data = finish_res.json()
    assert finish_data["ok"] is True
    assert finish_data["product_id"] == 10
    assert finish_data["status_code"] == "finished"
    assert finish_data["status_label"] == "다 썼어요"
    assert finish_data["is_finished"] is True
    assert finish_data["finished_at"] is not None

    # 3. 화장대 조회 시 활성 목록 및 루틴에서 빠지고 finished_items에 있음
    vanity_after = guest_client.get("/api/vanity").json()
    assert vanity_after["vanity_count"] == 0
    assert len(vanity_after["owned_items"]) == 0
    assert vanity_after["finished_count"] == 1
    assert len(vanity_after["finished_items"]) == 1
    finished_item = vanity_after["finished_items"][0]
    assert finished_item["product"]["product_id"] == 10
    assert finished_item["status_code"] == "finished"
    assert finished_item["is_finished"] is True
    assert finished_item["finished_at"] is not None

    # 루틴에서도 완전히 빠짐
    assert vanity_after["routines"][0]["steps"][1]["product"] is None
    assert vanity_after["routines"][1]["steps"][1]["product"] is None


def test_restore_product_flow(guest_client, vanity_products):
    """'다 썼어요' 처리된 제품을 복원하면 활성 화장대로 돌아와요."""
    guest_client.post("/api/vanity", json={"product_id": 20, "routine_types": ["day"]})
    guest_client.post("/api/vanity/products/20/finish")

    # 복원 (PATCH)
    restore_res = guest_client.patch("/api/vanity/products/20/restore")
    assert restore_res.status_code == 200
    restore_data = restore_res.json()
    assert restore_data["ok"] is True
    assert restore_data["product_id"] == 20
    assert restore_data["is_finished"] is False
    assert restore_data["finished_at"] is None

    # 활성 목록에 복귀 확인
    vanity = guest_client.get("/api/vanity").json()
    assert vanity["vanity_count"] == 1
    assert len(vanity["owned_items"]) == 1
    assert vanity["owned_items"][0]["product"]["product_id"] == 20
    assert vanity["finished_count"] == 0


def test_finish_preserves_usage_logs(guest_client, vanity_products):
    """제품을 다 썼어요로 변경해도 이전에 쌓은 사용 기록(product_usage_log)은 온전히 보존돼요."""
    guest_client.post("/api/vanity", json={"product_id": 30, "routine_types": ["night"]})

    # 사용 기록 등록 (v2 V1 API)
    log_res = guest_client.post("/api/products/30/usage-logs", json={
        "rating": 5,
        "repurchase_intent": "yes",
        "feel_tags": ["촉촉해요", "산뜻해요"],
        "recorded_date": "2026-12-28",
        "season": "winter",
        "memo": "한 통 다 비웠어요. 다음 세일 때 무조건 재구매!",
    })
    assert log_res.status_code == 201

    # 제품 다 썼어요 처리
    guest_client.post("/api/vanity/products/30/finish")

    # 사용 기록이 여전히 정상 조회되는지 검증
    logs_res = guest_client.get("/api/products/30/usage-logs")
    assert logs_res.status_code == 200
    logs_data = logs_res.json()
    assert logs_data["total"] == 1
    assert logs_data["items"][0]["rating"] == 5
    assert logs_data["items"][0]["repurchase_intent"] == "yes"
    assert logs_data["items"][0]["memo"] == "한 통 다 비웠어요. 다음 세일 때 무조건 재구매!"

    assert logs_data["latest_rating"] == 5
    assert logs_data["latest_repurchase_intent"] == "yes"


def test_repurchase_readd_finished_product(guest_client, vanity_products):
    """다 썼던 제품을 재구매하여 다시 POST /api/vanity로 추가하면 충돌 없이 활성화돼요."""
    guest_client.post("/api/vanity", json={"product_id": 10, "routine_types": []})
    guest_client.post("/api/vanity/products/10/finish")

    # 재구매 추가
    readd_res = guest_client.post("/api/vanity", json={"product_id": 10, "routine_types": ["day"]})
    assert readd_res.status_code == 201

    vanity = guest_client.get("/api/vanity").json()
    assert vanity["vanity_count"] == 1
    assert vanity["finished_count"] == 0
    assert vanity["owned_items"][0]["is_finished"] is False

    # 활성 제품을 다시 추가하려고 하면 기존대로 409 오류
    conflict_res = guest_client.post("/api/vanity", json={"product_id": 10, "routine_types": []})
    assert conflict_res.status_code == 409
    assert conflict_res.json()["error"]["code"] == "ALREADY_IN_VANITY"


def test_finish_not_in_vanity_error(guest_client, vanity_products):
    """화장대에 없는 제품을 finish 또는 restore하면 404 NOT_IN_VANITY를 반환해요."""
    res1 = guest_client.post("/api/vanity/products/999/finish")
    assert res1.status_code == 404
    assert res1.json()["error"]["code"] == "NOT_IN_VANITY"

    res2 = guest_client.post("/api/vanity/products/999/restore")
    assert res2.status_code == 404
    assert res2.json()["error"]["code"] == "NOT_IN_VANITY"


def test_web_page_finish_and_restore_form(guest_client, vanity_products):
    """웹 폼 (/vanity/products/{id}/finish, /restore) 리다이렉트 동작 테스트."""
    guest_client.post("/api/vanity", json={"product_id": 20, "routine_types": []})

    finish_form = guest_client.post("/vanity/products/20/finish", follow_redirects=False)
    assert finish_form.status_code == 303
    assert "/vanity/products/20?saved=1" in finish_form.headers["location"]

    v = guest_client.get("/api/vanity").json()
    assert v["finished_count"] == 1

    restore_form = guest_client.post("/vanity/products/20/restore", follow_redirects=False)
    assert restore_form.status_code == 303
    assert "/vanity/products/20?saved=1" in restore_form.headers["location"]

    v2 = guest_client.get("/api/vanity").json()
    assert v2["vanity_count"] == 1
    assert v2["finished_count"] == 0


def test_finish_and_restore_short_route_aliases(guest_client, vanity_products):
    """단축 경로 /api/vanity/{id}/finish 및 /restore (POST 및 PATCH) 동작 테스트."""
    guest_client.post("/api/vanity", json={"product_id": 30, "routine_types": []})

    # POST 단축 경로 finish
    finish_res = guest_client.post("/api/vanity/30/finish")
    assert finish_res.status_code == 200
    assert finish_res.json()["is_finished"] is True

    # PATCH 단축 경로 restore
    restore_res = guest_client.patch("/api/vanity/30/restore")
    assert restore_res.status_code == 200
    assert restore_res.json()["is_finished"] is False

    # PATCH 단축 경로 finish
    finish_patch = guest_client.patch("/api/vanity/30/finish")
    assert finish_patch.status_code == 200
    assert finish_patch.json()["is_finished"] is True

    # POST 단축 경로 restore
    restore_post = guest_client.post("/api/vanity/30/restore")
    assert restore_post.status_code == 200
    assert restore_post.json()["is_finished"] is False


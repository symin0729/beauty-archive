"""카드 5 화장대·루틴: 4-3~4-7·4-20 JSON API와 화면 주소 (API 명세서 4장·5장, 화면설계서 8-4·8-5·8-7)."""

import pytest
from sqlalchemy import text


@pytest.fixture
def products(db_session):
    with db_session() as db:
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, functional_check_status) VALUES "
            "(1, 'G1', '클렌저 P', 'A', 'cleanser', 'unconfirmed'), (2, 'G2', '토너 X', 'A', 'toner', 'unconfirmed'), "
            "(3, 'G3', '토너 Y', 'B', 'toner', 'unconfirmed'), (4, 'G4', '앰플 R', 'B', 'ampoule', 'unconfirmed'), "
            "(9, 'G9', '마스크팩', 'C', 'mask', 'unconfirmed')"
        ))
        db.commit()


def add(c, pid, routines=(), replace=False):
    return c.post("/api/vanity", json={"product_id": pid, "routine_types": list(routines), "replace": replace})


# ── 4-3 ──────────────────────────────────────────────────


def test_empty_vanity(guest_client, products):
    body = guest_client.get("/api/vanity").json()
    assert body["vanity_count"] == 0 and body["other_products"] == []
    assert [r["routine_type"] for r in body["routines"]] == ["main", "sub1", "sub2"]
    assert [s["category"] for s in body["routines"][0]["steps"]] == ["cleanser", "toner", "ampoule", "lotion/cream", "suncare"]
    assert all(s["product"] is None for r in body["routines"] for s in r["steps"])


def test_vanity_needs_user(client):
    assert client.get("/api/vanity").status_code == 401


# ── 4-4 ──────────────────────────────────────────────────


def test_add_to_routines_and_other(guest_client, products):
    res = add(guest_client, 2, ["main", "sub1"])
    assert res.status_code == 201 and res.json()["routine_types"] == ["main", "sub1"] and res.json()["replaced"] == []
    assert res.json()["added_at"].endswith("+09:00")
    add(guest_client, 4)  # 루틴 없이 → 그 외 보유 제품
    add(guest_client, 9)  # 5단계 밖도 그 외 보유 제품에는 들어감
    body = guest_client.get("/api/vanity").json()
    assert body["vanity_count"] == 3
    main = body["routines"][0]
    assert main["count"] == 1 and main["steps"][1]["product"]["product_id"] == 2
    assert [g["category"] for g in body["other_products"]] == ["ampoule", "mask"]  # 루틴 단계 순, 그 밖은 뒤


def test_add_errors(guest_client, products):
    assert add(guest_client, 999).json()["error"]["code"] == "PRODUCT_NOT_FOUND"
    add(guest_client, 2)
    assert add(guest_client, 2).status_code == 409  # ALREADY_IN_VANITY
    res = add(guest_client, 9, ["main"])
    assert res.status_code == 422 and res.json()["error"]["code"] == "CATEGORY_NOT_IN_ROUTINE"
    assert add(guest_client, 3, ["evening"]).json()["error"]["code"] == "INVALID_REQUEST"
    assert guest_client.get("/api/vanity").json()["vanity_count"] == 1  # 실패한 것은 저장 안 됨


def test_add_occupied_then_replace(guest_client, products):
    add(guest_client, 2, ["main"])
    res = add(guest_client, 3, ["main"])
    assert res.status_code == 409
    err = res.json()["error"]
    assert err["code"] == "ROUTINE_STEP_OCCUPIED"
    assert err["message"] == "메인 루틴 토너 자리에 '토너 X'가 있어요. '토너 Y'로 바꿀까요?"
    assert err["details"]["current_product"]["product_id"] == 2 and err["details"]["new_product"]["product_id"] == 3
    assert guest_client.get("/api/vanity").json()["vanity_count"] == 1  # 아무것도 안 바뀜

    res = add(guest_client, 3, ["main"], replace=True)
    assert res.json()["replaced"] == [{"routine_type": "main", "category": "toner", "product_id": 2}]
    body = guest_client.get("/api/vanity").json()
    assert body["routines"][0]["steps"][1]["product"]["product_id"] == 3
    assert body["other_products"][0]["items"][0]["product"]["product_id"] == 2  # X는 화장대에 남음


# ── 4-6, 4-7 ─────────────────────────────────────────────


def test_put_and_remove_routine(guest_client, products):
    add(guest_client, 2)
    res = guest_client.post("/api/routines/sub2/items", json={"product_id": 2})
    assert res.status_code == 201 and res.json()["routine_type"] == "sub2" and res.json()["count"] == 1
    assert res.json()["replaced_product_id"] is None
    # 같은 제품을 또 넣어도 오류 없음
    assert guest_client.post("/api/routines/sub2/items", json={"product_id": 2}).status_code == 201
    # 다른 제품이 자리에 있으면 물어봄 → replace
    add(guest_client, 3)
    assert guest_client.post("/api/routines/sub2/items", json={"product_id": 3}).status_code == 409
    res = guest_client.post("/api/routines/sub2/items", json={"product_id": 3, "replace": True})
    assert res.json()["replaced_product_id"] == 2
    # 빼기: 루틴에서만 빠지고 화장대에 남음
    assert guest_client.delete("/api/routines/sub2/items/3").status_code == 204
    assert guest_client.delete("/api/routines/sub2/items/3").json()["error"]["code"] == "NOT_IN_ROUTINE"
    assert guest_client.get("/api/vanity").json()["vanity_count"] == 2


def test_put_errors(guest_client, products):
    assert guest_client.post("/api/routines/main/items", json={"product_id": 2}).json()["error"]["code"] == "NOT_IN_VANITY"
    add(guest_client, 9)
    assert guest_client.post("/api/routines/main/items", json={"product_id": 9}).json()["error"]["code"] == "CATEGORY_NOT_IN_ROUTINE"
    assert guest_client.post("/api/routines/night/items", json={"product_id": 9}).status_code == 422


# ── 4-5, 4-20 ────────────────────────────────────────────


def test_delete_one_and_many(guest_client, products):
    add(guest_client, 1, ["main", "sub1"])
    add(guest_client, 2)
    add(guest_client, 4, ["main"])
    res = guest_client.post("/api/vanity/delete", json={"product_ids": [1, 2]})
    assert res.json() == {"deleted_product_ids": [1, 2], "removed_from_routines": [{"product_id": 1, "routine_types": ["main", "sub1"]}]}
    body = guest_client.get("/api/vanity").json()
    assert body["vanity_count"] == 1 and body["routines"][0]["steps"][0]["product"] is None
    assert guest_client.delete("/api/vanity/4").status_code == 204
    assert guest_client.delete("/api/vanity/4").json()["error"]["code"] == "NOT_IN_VANITY"


def test_delete_all_or_nothing(guest_client, products):
    add(guest_client, 1)
    assert guest_client.post("/api/vanity/delete", json={"product_ids": [1, 999]}).status_code == 404
    assert guest_client.get("/api/vanity").json()["vanity_count"] == 1
    assert guest_client.post("/api/vanity/delete", json={"product_ids": []}).status_code == 422


def test_users_do_not_share_vanity(client, guest_client, products):
    add(guest_client, 1)
    other = client.__class__(client.app)
    other.post("/start", data={"agree_terms": "on", "age_confirmed": "on"})
    assert other.get("/api/vanity").json()["vanity_count"] == 0


# ── 화면 주소 ─────────────────────────────────────────────


@pytest.fixture
def seen(monkeypatch):
    from fastapi.responses import HTMLResponse

    from backend.features.vanity import pages

    box = {}

    def fake_render(request, template, context, status_code=200):
        box.update(template=template, context=context, status=status_code)
        return HTMLResponse("ok", status_code=status_code)

    monkeypatch.setattr(pages, "render", fake_render)
    return box


def test_vanity_page(guest_client, products, seen):
    add(guest_client, 2, ["sub1"])
    guest_client.get("/vanity", params={"routine": "sub1"})
    ctx = seen["context"]
    assert seen["template"] == "features/vanity/vanity.html"
    assert ctx["vanity_count"] == 1 and ctx["routine"] == "sub1" and ctx["mode"] is None and ctx["nickname"] is None
    guest_client.get("/vanity", params={"mode": "select", "routine": "zzz"})
    ctx = seen["context"]
    assert ctx["routine"] == "main" and ctx["mode"] == "select"
    assert ctx["select_groups"] == [{"category": "toner", "items": [{"product": ctx["routines"][1]["steps"][1]["product"], "routine_types": ["sub1"]}]}]


def test_add_page_and_post(guest_client, products, seen):
    add(guest_client, 2, ["main"])
    guest_client.get("/vanity/add", params={"product_id": 3})
    ctx = seen["context"]
    assert seen["template"] == "features/vanity/add.html"
    assert ctx["already_in_vanity"] is False and ctx["can_use_routine"] is True
    assert ctx["slots"][0]["current_product"]["product_id"] == 2 and ctx["slots"][1]["current_product"] is None
    guest_client.get("/vanity/add", params={"product_id": 9})
    assert seen["context"]["can_use_routine"] is False and seen["context"]["slots"] == []

    res = guest_client.post("/vanity/add", data={"product_id": 3, "routine_types": ["main", "sub2"]}, follow_redirects=False)
    assert res.status_code == 303 and res.headers["location"] == "/vanity"
    main = guest_client.get("/api/vanity").json()["routines"][0]
    assert main["steps"][1]["product"]["product_id"] == 2  # 검색 추가는 기존 루틴을 바꾸지 않음
    assert guest_client.get("/api/vanity").json()["routines"][2]["count"] == 0


def test_delete_page_confirm_then_delete(guest_client, products, seen):
    add(guest_client, 1, ["main"])
    add(guest_client, 2)
    guest_client.post("/vanity/delete", data={"product_ids": [1, 2]})
    ctx = seen["context"]
    assert seen["template"] == "common/components/confirm.html"
    assert ctx["message"] == "2개를 삭제해요. '클렌저 P'는 메인 루틴에도 들어 있어서 루틴에서도 빠져요."
    assert ctx["hidden"] == [{"name": "product_ids", "value": "1"}, {"name": "product_ids", "value": "2"}, {"name": "confirmed", "value": "yes"}]
    assert guest_client.get("/api/vanity").json()["vanity_count"] == 2  # 확인 화면은 아무것도 안 바꿈

    res = guest_client.post("/vanity/delete", data={"product_ids": [1, 2], "confirmed": "yes"}, follow_redirects=False)
    assert res.status_code == 303 and guest_client.get("/api/vanity").json()["vanity_count"] == 0


def test_delete_page_nothing_chosen(guest_client, products, seen):
    res = guest_client.post("/vanity/delete", data={})
    assert res.status_code == 422 and seen["context"]["errors"] == {"product_ids": "삭제할 제품을 골라 주세요"}
    assert seen["context"]["mode"] == "select"


def test_routine_pages(guest_client, products, seen):
    add(guest_client, 2, ["main"])
    add(guest_client, 3)
    guest_client.post("/routines/main/add", data={"product_id": 3})
    ctx = seen["context"]
    assert seen["template"] == "common/components/confirm.html" and ctx["confirm_label"] == "바꾸기"
    assert {"name": "replace", "value": "yes"} in ctx["hidden"]
    res = guest_client.post("/routines/main/add", data={"product_id": 3, "replace": "yes"}, follow_redirects=False)
    assert res.headers["location"] == "/vanity"
    res = guest_client.post("/routines/sub1/add", data={"product_id": 2}, follow_redirects=False)
    assert res.headers["location"] == "/vanity?routine=sub1"
    res = guest_client.post("/routines/sub1/2/remove", follow_redirects=False)
    assert res.status_code == 303 and res.headers["location"] == "/vanity?routine=sub1"


def test_pages_need_user(client):
    assert client.get("/vanity", follow_redirects=False).headers["location"] == "/"

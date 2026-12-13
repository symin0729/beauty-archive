"""4-22 내 정보 전체 지우기: DELETE /api/me, POST /me/delete (API 명세서 4-22·5장, 화면설계서 7-4)."""

from fastapi.testclient import TestClient
from sqlalchemy import text

from backend.common.auth import GUEST_COOKIE, MEMBER_COOKIE
from main import app

GOOD = {"skin_type": "dry", "sensitivity": "normal"}
USER_TABLES = ("app_user", "user_profile", "user_vanity_product", "user_routine_item", "analysis_run", "comparison_run")


def _fill_user_data(Session) -> int:
    """화장대·루틴·분석·비교 기록까지 있는 사용자로 만든다 (아직 그 API가 없어서 DB에 직접 넣음)."""
    with Session() as db:
        user_id = db.execute(text("SELECT MAX(user_id) FROM app_user")).scalar_one()
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, functional_check_status) "
            "VALUES (1, 'G1', '토너 X', '브랜드A', 'toner', 'unconfirmed'), (2, 'G2', '크림 Y', '브랜드A', 'lotion/cream', 'unconfirmed')"
        ))
        db.execute(text(
            "INSERT INTO user_vanity_product (user_id, product_id, added_at) VALUES (:u, 1, 'now'), (:u, 2, 'now')"
        ), {"u": user_id})
        db.execute(text(
            "INSERT INTO user_routine_item (user_id, routine_type, category, product_id, added_at) "
            "VALUES (:u, 'main', 'toner', 1, 'now')"
        ), {"u": user_id})
        db.execute(text(
            "INSERT INTO analysis_run (user_id, analysis_type, routine_type, product_ids, result_status, result_json, "
            "data_version, rule_version, created_at) VALUES (:u, 'routine', 'main', '[1]', 'no_overlap', '{}', 'd', 'r', 'now')"
        ), {"u": user_id})
        db.execute(text(
            "INSERT INTO comparison_run (user_id, base_product_id, product_ids, result_json, data_version, rule_version, "
            "created_at) VALUES (:u, 1, '[2]', '{}', 'd', 'r', 'now')"
        ), {"u": user_id})
        db.commit()
    return user_id


def _counts(Session, user_id: int) -> dict[str, int]:
    with Session() as db:
        return {
            t: db.execute(text(f"SELECT COUNT(*) FROM {t} WHERE user_id = :u"), {"u": user_id}).scalar_one()
            for t in USER_TABLES
        }


def test_api_deletes_everything_and_cookie(member_client, db_session):
    member_client.put("/api/profile", json=GOOD)
    user_id = _fill_user_data(db_session)
    assert all(_counts(db_session, user_id).values())  # 표마다 1줄 이상 있음

    res = member_client.delete("/api/me")
    assert res.status_code == 204
    assert MEMBER_COOKIE in res.headers["set-cookie"] and "Max-Age=0" in res.headers["set-cookie"]
    assert _counts(db_session, user_id) == {t: 0 for t in USER_TABLES}
    with db_session() as db:  # 제품 같은 기초 데이터는 그대로
        assert db.execute(text("SELECT COUNT(*) FROM product")).scalar_one() == 2


def test_same_cookie_after_delete_is_no_user(guest_client):
    token = guest_client.cookies.get(GUEST_COOKIE)
    guest_client.delete("/api/me")
    guest_client.cookies.set(GUEST_COOKIE, token)  # 지운 쿠키를 다시 보내도
    res = guest_client.get("/api/profile")
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "NO_USER"


def test_other_users_are_kept(client, member_client, db_session):
    other = TestClient(app)
    other.post("/start", data={"agree_terms": "on", "age_confirmed": "on"})
    other.get("/auth/callback/kakao?code=other_user&return_to=/vanity")
    other.put("/api/profile", json=GOOD)
    member_client.delete("/api/me")
    assert other.get("/api/profile").json()["skin_type"] == "dry"


def test_page_asks_first_and_changes_nothing(guest_client, db_session):
    user_id = _fill_user_data(db_session)
    res = guest_client.post("/me/delete", follow_redirects=False)
    assert res.status_code == 200
    assert "화장대 제품 2개" in res.text
    assert "모두 지우기" in res.text
    assert _counts(db_session, user_id)["app_user"] == 1  # 아직 안 지움


def test_page_confirmed_deletes_and_goes_to_start(guest_client, db_session):
    user_id = _fill_user_data(db_session)
    res = guest_client.post("/me/delete", data={"confirmed": "yes"}, follow_redirects=False)
    assert res.status_code == 303
    assert res.headers["location"] == "/"
    assert _counts(db_session, user_id) == {t: 0 for t in USER_TABLES}
    # 다음에 시작 화면에 오면 처음 온 사람
    assert guest_client.get("/", follow_redirects=False).status_code == 200


def test_page_without_user_goes_to_start(client):
    res = client.post("/me/delete", data={"confirmed": "yes"}, follow_redirects=False)
    assert res.status_code == 303 and res.headers["location"] == "/"

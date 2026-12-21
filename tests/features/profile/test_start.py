"""S-00 시작: POST /start, GET / 확인 (API 명세서 1-1·5-1, 화면설계서 8-1)."""

import pytest
from sqlalchemy import text

from backend.common.auth import GUEST_COOKIE, hash_token
from backend.config import TERMS_VERSION


def _users(Session):
    with Session() as db:
        return db.execute(text("SELECT user_type, guest_token, terms_version, terms_agreed_at FROM app_user")).all()


def test_start_creates_guest_and_cookie(client, db_session):
    res = client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"}, follow_redirects=False)
    assert res.status_code == 303
    assert res.headers["location"] == "/home"

    cookie = res.headers["set-cookie"]
    assert cookie.startswith(f"{GUEST_COOKIE}=")
    assert "HttpOnly" in cookie

    users = _users(db_session)
    assert len(users) == 1
    user_type, token, version, agreed_at = users[0]
    assert user_type == "guest"
    assert version == TERMS_VERSION
    assert agreed_at
    cookie_value = res.cookies[GUEST_COOKIE]
    assert len(cookie_value) >= 32  # 추측할 수 없을 만큼 긴 문자열
    assert not cookie_value.isdigit()  # 사용자 번호를 그대로 넣지 않음
    assert token != cookie_value  # DB에는 쿠키 값을 그대로 두지 않음
    assert token == hash_token(cookie_value)


@pytest.mark.parametrize(
    "data, missing",
    [
        ({}, {"agree_terms", "age_confirmed"}),
        ({"age_confirmed": "on"}, {"agree_terms"}),
        ({"agree_terms": "on"}, {"age_confirmed"}),
    ],
)
def test_start_needs_both_checks(client, db_session, data, missing):
    res = client.post("/start", data=data, follow_redirects=False)
    assert res.status_code == 422
    if "agree_terms" in missing:
        assert "정책에 동의해야 시작할 수 있어요" in res.text
    if "age_confirmed" in missing:
        assert "만 14세 이상만 이용할 수 있어요" in res.text
    assert GUEST_COOKIE not in res.headers.get("set-cookie", "")
    assert _users(db_session) == []  # 사용자를 만들지 않음


def test_first_visit_shows_start(client):
    res = client.get("/", follow_redirects=False)
    assert res.status_code == 200


def test_returning_user_goes_to_home(client):
    client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"}, follow_redirects=False)
    res = client.get("/", follow_redirects=False)  # 같은 브라우저(쿠키 있음)로 다시 옴
    assert res.status_code == 303
    assert res.headers["location"] == "/home"


def test_unknown_cookie_is_treated_as_new(client):
    """DB를 다시 만들었거나 전체 지우기 뒤처럼 쿠키만 남은 경우 → 처음 온 사람."""
    client.cookies.set(GUEST_COOKIE, "unknown-token")
    res = client.get("/", follow_redirects=False)
    assert res.status_code == 200


def test_intro_shows_start_even_for_returning_user(client):
    """발표 시연: ?intro=1이면 쿠키가 있어도 소개·동의 화면을 보여 준다."""
    client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"}, follow_redirects=False)
    res = client.get("/?intro=1", follow_redirects=False)
    assert res.status_code == 200


def test_start_again_keeps_same_guest(client, db_session):
    """이미 시작한 사람이 다시 동의해도 새 비회원을 만들지 않고 쿠키도 그대로 둔다."""
    first = client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"}, follow_redirects=False)
    cookie_before = first.cookies[GUEST_COOKIE]

    again = client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"}, follow_redirects=False)
    assert again.status_code == 303
    assert again.headers["location"] == "/home"
    assert GUEST_COOKIE not in again.cookies  # 쿠키를 바꾸지 않음
    assert client.cookies[GUEST_COOKIE] == cookie_before
    assert len(_users(db_session)) == 1


def test_start_again_still_needs_checks(client, db_session):
    """다시 시작할 때도 동의 체크가 빠지면 안내 문구를 보여 준다."""
    client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"}, follow_redirects=False)
    res = client.post("/start", data={"agree_terms": "on"}, follow_redirects=False)
    assert res.status_code == 422
    assert len(_users(db_session)) == 1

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


def _users_with_consent(Session):
    with Session() as db:
        return db.execute(
            text(
                "SELECT user_type, guest_token, terms_version, terms_agreed_at, skin_condition_agreed, skin_condition_agreed_at FROM app_user"
            )
        ).all()


def test_start_with_optional_skin_condition_agreed(client, db_session):
    """선택 약관인 피부 상태 정보 수집·이용에 동의하면 동의 여부와 일시가 저장된다."""
    res = client.post(
        "/start",
        data={
            "agree_terms": "on",
            "age_confirmed": "on",
            "skin_condition_agreed": "on",
        },
        follow_redirects=False,
    )
    assert res.status_code == 303
    assert res.headers["location"] == "/home"

    users = _users_with_consent(db_session)
    assert len(users) == 1
    _, _, _, _, agreed, agreed_at = users[0]
    assert agreed == 1
    assert agreed_at is not None
    assert len(agreed_at) > 0


def test_start_without_optional_skin_condition_agreed(client, db_session):
    """선택 약관에 동의하지 않아도 필수를 만족하면 시작할 수 있고, 동의 여부는 0, 일시는 None으로 남는다."""
    res = client.post(
        "/start",
        data={
            "agree_terms": "on",
            "age_confirmed": "on",
        },
        follow_redirects=False,
    )
    assert res.status_code == 303
    assert res.headers["location"] == "/home"

    users = _users_with_consent(db_session)
    assert len(users) == 1
    _, _, _, _, agreed, agreed_at = users[0]
    assert agreed == 0
    assert agreed_at is None


def test_start_returning_user_can_update_optional_consent(client, db_session):
    """기존 사용자가 추후 선택 동의를 체크하고 다시 요청하면 선택 동의 상태가 업데이트된다."""
    # 1. 처음에는 선택 동의 없이 시작
    client.post(
        "/start",
        data={"agree_terms": "on", "age_confirmed": "on"},
        follow_redirects=False,
    )
    users = _users_with_consent(db_session)
    assert users[0][4] == 0

    # 2. 다시 /start 에서 선택 동의 포함하여 제출
    res = client.post(
        "/start",
        data={
            "agree_terms": "on",
            "age_confirmed": "on",
            "skin_condition_agreed": "on",
        },
        follow_redirects=False,
    )
    assert res.status_code == 303
    users_after = _users_with_consent(db_session)
    assert len(users_after) == 1
    assert users_after[0][4] == 1
    assert users_after[0][5] is not None


def test_start_html_contains_optional_skin_condition_consent(client):
    """시안(SVG) 기준 선택 피부정보 동의 UI 마크업, 안내 문구, 모달 링크 및 전체 동의 분리 검증."""
    res = client.get("/", follow_redirects=False)
    assert res.status_code == 200
    html = res.text

    # SVG 아이디 및 요소 확인
    assert 'id="optional-consent-skin-condition"' in html
    assert 'id="skin_condition_agreed"' in html
    assert 'name="skin_condition_agreed"' in html
    assert "[선택]" in html
    assert "피부 상태 정보 수집·이용 동의" in html
    assert "붉은기·트러블 등 피부 상태 정보 수집 및 보관" in html

    # 클래스 분리 검증: 필수 항목은 req-term-check, 선택 항목은 opt-term-check
    assert 'class="opt-term-check"' in html
    # 전체 동의 스크립트가 .req-term-check 만 선택하여 전체 동의 시 선택 약관은 체크되지 않음을 보장
    assert "document.querySelectorAll('.req-term-check')" in html

    # 모달 연동 및 상세 내용 안내 검증
    assert "openStartModal('skinConditionModal')" in html
    assert 'id="skinConditionModal"' in html
    assert "피부 상태 정보 수집·이용 안내" in html
    assert "붉은기, 속당김, 트러블, 피지·유분" in html
    assert "[보유 기간 정책 확정 후 반영 예정 / 회원 탈퇴 또는 동의 철회 시 즉시 파기]" in html


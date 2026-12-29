"""S-00-1 프로필: JSON API 4-12~4-15와 화면 주소 /profile 확인 (API 명세서 4장·5-1, 화면설계서 8-3)."""

from fastapi.testclient import TestClient
from sqlalchemy import text

from main import app

GOOD = {"skin_type": "combination", "sensitivity": "sensitive"}


# ── 4-15 선택지 ──────────────────────────────────────────


def test_options_come_from_seed(client):
    res = client.get("/api/profile/options")
    assert res.status_code == 200
    body = res.json()
    assert [o["code"] for o in body["skin_type"]] == ["dry", "oily", "combination", "normal"]
    assert [o["code"] for o in body["sensitivity"]] == ["sensitive", "normal", "unknown"]
    assert len(body["skin_concerns"]) == 9 and body["skin_concerns"][-1]["code"] == "other"
    assert body["sensitivity_help"].startswith("새 화장품을 쓰면")


# ── 4-12 ~ 4-14 JSON API ─────────────────────────────────


def test_profile_needs_user(client):
    res = client.get("/api/profile")
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "NO_USER"


def test_guest_is_forbidden(guest_client):
    """비회원은 프로필 API에 접근할 수 없다 (403 MEMBER_ONLY)."""
    res = guest_client.get("/api/profile")
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "MEMBER_ONLY"

    res = guest_client.put("/api/profile", json=GOOD)
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "MEMBER_ONLY"

    res = guest_client.delete("/api/profile")
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "MEMBER_ONLY"


def test_empty_profile_is_not_error(member_client):
    res = member_client.get("/api/profile")
    assert res.status_code == 200
    assert res.json() == {
        "nickname": None,
        "skin_type": None,
        "sensitivity": None,
        "skin_concerns_agreed": False,
        "skin_concerns": [],
        "skin_concerns_other": None,
        "updated_at": None,
    }


def test_save_and_read(member_client):
    res = member_client.put(
        "/api/profile",
        json={
            **GOOD,
            "nickname": "  민트  ",
            "skin_concerns_agreed": True,
            "skin_concerns": ["pore", "acne", "other"],
            "skin_concerns_other": " 홍조 ",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["nickname"] == "민트"  # 앞뒤 공백 지움
    assert body["skin_concerns"] == ["pore", "acne", "other"]
    assert body["skin_concerns_other"] == "홍조"
    assert body["updated_at"].endswith("+09:00")  # 한국 시간
    assert member_client.get("/api/profile").json() == body


def test_missing_required_is_invalid(member_client):
    res = member_client.put("/api/profile", json={"skin_type": "dry"})
    assert res.status_code == 422
    assert res.json()["error"] == {"code": "INVALID_REQUEST", "message": "민감도를 골라 주세요"}


def test_concerns_need_agreement(member_client):
    res = member_client.put("/api/profile", json={**GOOD, "skin_concerns": ["acne"]})
    assert res.status_code == 422
    assert res.json()["error"]["message"] == "피부 고민을 저장하려면 동의에 체크해 주세요"


def test_unknown_code_and_too_long_nickname(member_client):
    assert member_client.put("/api/profile", json={"skin_type": "oil", "sensitivity": "normal"}).status_code == 422
    res = member_client.put("/api/profile", json={**GOOD, "skin_concerns_agreed": True, "skin_concerns": ["x"]})
    assert res.status_code == 422
    assert member_client.put("/api/profile", json={**GOOD, "nickname": "가" * 21}).status_code == 422
    assert member_client.put("/api/profile", json={**GOOD, "nickname": "가" * 20}).status_code == 200


def test_other_text_only_with_other(member_client):
    body = member_client.put(
        "/api/profile",
        json={**GOOD, "skin_concerns_agreed": True, "skin_concerns": ["acne"], "skin_concerns_other": "홍조"},
    ).json()
    assert body["skin_concerns_other"] is None


def test_unagree_removes_concerns(member_client, db_session):
    member_client.put(
        "/api/profile",
        json={**GOOD, "skin_concerns_agreed": True, "skin_concerns": ["other"], "skin_concerns_other": "홍조"},
    )
    body = member_client.put("/api/profile", json={**GOOD, "skin_concerns_agreed": False}).json()
    assert body["skin_concerns_agreed"] is False
    assert body["skin_concerns"] == [] and body["skin_concerns_other"] is None
    with db_session() as db:
        row = db.execute(text("SELECT skin_concerns_agreed_at, skin_concerns FROM user_profile")).one()
    assert row == (None, "[]")  # DB에서도 지워짐


def test_agreed_at_kept_when_saving_again(member_client, db_session):
    member_client.put("/api/profile", json={**GOOD, "skin_concerns_agreed": True, "skin_concerns": ["acne"]})
    with db_session() as db:
        first = db.execute(text("SELECT skin_concerns_agreed_at FROM user_profile")).scalar()
    member_client.put("/api/profile", json={**GOOD, "skin_concerns_agreed": True, "skin_concerns": ["pore"]})
    with db_session() as db:
        assert db.execute(text("SELECT skin_concerns_agreed_at FROM user_profile")).scalar() == first


def test_reset(member_client):
    member_client.put("/api/profile", json=GOOD)
    assert member_client.delete("/api/profile").status_code == 204
    assert member_client.get("/api/profile").json()["skin_type"] is None


def test_users_do_not_see_each_other(client, member_client):
    member_client.put("/api/profile", json={**GOOD, "nickname": "민트"})
    other = TestClient(app)
    other.post("/start", data={"agree_terms": "on", "age_confirmed": "on"})
    other.get("/auth/callback/kakao?code=other_person&return_to=/vanity")
    assert other.get("/api/profile").json()["nickname"] is None


# ── 화면 주소 ─────────────────────────────────────────────


def test_profile_page_without_user_goes_to_start(client):
    res = client.get("/profile", follow_redirects=False)
    assert res.status_code == 303
    assert res.headers["location"] == "/"


def test_profile_page_guest_goes_to_login_guide(guest_client):
    """비회원이 프로필 화면에 접근하면 로그인 안내 화면으로 리다이렉트된다."""
    res = guest_client.get("/profile", follow_redirects=False)
    assert res.status_code == 303
    assert res.headers["location"] == "/auth/login-guide?return_to=/profile"


def test_profile_page_opens_for_member(member_client):
    assert member_client.get("/profile").status_code == 200


def test_guest_cannot_post_profile(guest_client):
    res = guest_client.post(
        "/profile",
        data={"nickname": "민트", **GOOD},
        follow_redirects=False,
    )
    assert res.status_code == 303
    assert res.headers["location"].startswith("/auth/login-guide")


def test_form_save_goes_to_vanity(member_client):
    res = member_client.post(
        "/profile",
        data={
            "nickname": "민트",
            **GOOD,
            "skin_concerns_agreed": "on",
            "skin_concerns": ["acne", "other"],  # 같은 이름 여러 번 (API 명세서 5-1)
            "skin_concerns_other": "홍조",
        },
        follow_redirects=False,
    )
    assert res.status_code == 303
    assert res.headers["location"] == "/vanity"
    body = member_client.get("/api/profile").json()
    assert body["skin_concerns"] == ["acne", "other"]
    assert body["skin_concerns_other"] == "홍조"


def test_form_errors_show_on_same_page(member_client):
    res = member_client.post("/profile", data={"skin_concerns": ["acne"]}, follow_redirects=False)
    assert res.status_code == 422
    for message in ("피부 타입을 골라 주세요", "민감도를 골라 주세요", "피부 고민을 저장하려면 동의에 체크해 주세요"):
        assert message in res.text
    assert member_client.get("/api/profile").json()["skin_type"] is None  # 저장 안 됨


def test_form_reset(member_client):
    member_client.put("/api/profile", json=GOOD)
    res = member_client.post("/profile/reset", follow_redirects=False)
    assert res.status_code == 303 and res.headers["location"] == "/profile"
    assert member_client.get("/api/profile").json()["skin_type"] is None


# ── 4-36 선택 피부 상태 정보 동의 API ────────────────────────


def test_skin_consent_get_and_patch(guest_client):
    """비회원/회원 모두 /api/me/skin-consent로 피부 상태 정보 동의 여부를 조회 및 변경할 수 있다."""
    # 1. guest_client는 /start에서 동의(True) 완료된 상태
    res = guest_client.get("/api/me/skin-consent")
    assert res.status_code == 200
    data = res.json()
    assert data["skin_condition_agreed"] is True
    assert data["skin_condition_agreed_at"] is not None

    # 2. 동의 철회 (PATCH False)
    res2 = guest_client.patch("/api/me/skin-consent", json={"skin_condition_agreed": False})
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["skin_condition_agreed"] is False
    assert data2["skin_condition_agreed_at"] is None

    # 3. 철회 후 재조회 검증
    res3 = guest_client.get("/api/me/skin-consent")
    assert res3.status_code == 200
    assert res3.json()["skin_condition_agreed"] is False

    # 4. 재동의 (PATCH True)
    res4 = guest_client.patch("/api/me/skin-consent", json={"skin_condition_agreed": True})
    assert res4.status_code == 200
    data4 = res4.json()
    assert data4["skin_condition_agreed"] is True
    assert data4["skin_condition_agreed_at"] is not None




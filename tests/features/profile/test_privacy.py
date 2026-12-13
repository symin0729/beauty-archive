"""S-00-2 개인정보 처리방침 GET /privacy (API 명세서 5장, 화면설계서 8-2)."""

from backend.config import TERMS_VERSION


def test_privacy_opens_before_agreement(client):
    res = client.get("/privacy", follow_redirects=False)
    assert res.status_code == 200  # 시작 화면으로 보내지 않음
    assert TERMS_VERSION in res.text


def test_privacy_opens_for_guest_too(guest_client):
    assert guest_client.get("/privacy", follow_redirects=False).status_code == 200

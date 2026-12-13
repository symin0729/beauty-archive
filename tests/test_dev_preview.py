"""개발용 화면 미리보기 (backend/dev/preview.py) 테스트."""

from fastapi.testclient import TestClient

from backend.dev import preview
from main import app

client = TestClient(app)


def test_list_shows_all_screens():
    response = client.get("/dev/preview")
    assert response.status_code == 200
    for screen in preview.SCREENS:
        assert f"/dev/preview/{screen}" in response.text


def test_every_screen_has_default_sample():
    for screen in preview.SCREENS:
        assert "default" in preview.sample_names(screen)


def test_vanity_sample_matches_api_shape():
    # API 명세서 4-3: 루틴은 항상 3개, 단계는 항상 5개, count는 제품이 있는 단계 수
    for sample in preview.sample_names("vanity"):
        data = preview.load_sample("vanity", sample)
        assert [r["routine_type"] for r in data["routines"]] == ["main", "sub1", "sub2"]
        for routine in data["routines"]:
            assert len(routine["steps"]) == 5
            assert routine["count"] == sum(1 for s in routine["steps"] if s["product"])
        assert "_설명" not in data


def test_missing_template_shows_guide_not_error(monkeypatch):
    # 템플릿이 아직 없으면 오류 대신 안내와 넘어갈 값을 보여 준다
    monkeypatch.setitem(preview.SCREENS, "vanity", ("S-01 내 화장대", "features/vanity/not_created.html", "8-4"))
    response = client.get("/dev/preview/vanity?sample=empty")
    assert response.status_code == 200
    assert "vanity_count" in response.text


def test_unknown_screen_and_sample_are_404():
    assert client.get("/dev/preview/nope").status_code == 404
    assert client.get("/dev/preview/vanity?sample=nope").status_code == 404


def test_existing_template_is_rendered(monkeypatch):
    # 템플릿이 있으면 가짜 데이터로 그린다 (여기서는 이미 있는 base.html로 확인)
    monkeypatch.setitem(preview.SCREENS, "vanity", ("S-01 내 화장대", "base.html", "8-4"))
    response = client.get("/dev/preview/vanity")
    assert response.status_code == 200
    assert '<main class="page"' in response.text

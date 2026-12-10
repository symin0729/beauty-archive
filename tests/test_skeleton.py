"""프로젝트 뼈대 확인 테스트: 서버가 켜지는지, 오류 응답 모양이 API 명세서 2-2와 같은지."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.common.errors import AppError, register_error_handlers
from main import app


def test_server_starts_and_docs_open():
    client = TestClient(app)
    assert client.get("/docs").status_code == 200


def test_static_css_is_served():
    client = TestClient(app)
    assert client.get("/static/css/app.css").status_code == 200


def _test_app() -> FastAPI:
    """오류 처리만 확인하려고 만든 작은 앱 (실제 주소는 기능을 만들 때 추가)."""
    test_app = FastAPI()
    register_error_handlers(test_app)

    @test_app.get("/api/sample/{product_id}")
    def api_sample(product_id: int):
        raise AppError("PRODUCT_NOT_FOUND")

    @test_app.get("/page-needs-user")
    def page_needs_user():
        raise AppError("NO_USER")

    return test_app


def test_api_error_shape():
    client = TestClient(_test_app())
    res = client.get("/api/sample/1")
    assert res.status_code == 404
    assert res.json() == {"error": {"code": "PRODUCT_NOT_FOUND", "message": "등록되지 않은 제품입니다."}}


def test_validation_error_becomes_invalid_request():
    client = TestClient(_test_app())
    res = client.get("/api/sample/not-a-number")
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "INVALID_REQUEST"


def test_page_without_user_goes_to_start():
    client = TestClient(_test_app())
    res = client.get("/page-needs-user", follow_redirects=False)
    assert res.status_code == 303
    assert res.headers["location"] == "/"

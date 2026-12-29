"""오류 응답 한곳 정의 (API 명세서 2-2, 공통규칙 3.4).

- 기능 코드는 `raise AppError("PRODUCT_NOT_FOUND")`처럼 코드만 넘긴다.
- `/api/...` 주소는 `{"error": {"code", "message"}}` JSON으로,
  화면 주소는 공통 안내 화면(`common/components/error.html`)으로 보낸다 (결정표 H3).
- 화면 주소에서 사용자가 없으면(`NO_USER`) 시작 화면 `/`로 보낸다 (API 명세서 1-1).
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

from backend.common.templates import templates
from backend.config import FRONTEND_DIR

# code: (HTTP 상태, 화면 안내 문구) — API 명세서 2-2 표와 같게 유지한다.
ERRORS: dict[str, tuple[int, str]] = {
    "PRODUCT_NOT_FOUND": (404, "등록되지 않은 제품이에요."),
    "INGREDIENT_NOT_FOUND": (404, "등록되지 않은 성분이에요."),  # S9 성분 조회 (H-8)
    "ALREADY_IN_VANITY": (409, "이미 내 화장대에 있는 제품이에요."),
    "NOT_IN_VANITY": (404, "내 화장대에 없는 제품이에요. 먼저 화장대에 추가해 주세요."),
    "NOT_IN_ROUTINE": (404, "이 루틴에 없는 제품이에요."),
    "ROUTINE_STEP_OCCUPIED": (409, "이 단계에 이미 다른 제품이 있어요. 바꿀까요?"),
    "CATEGORY_NOT_IN_ROUTINE": (422, "이 제품은 루틴 단계에 넣을 수 없어요. 그 외 보유 제품으로 보관돼요."),
    "NO_USER": (401, "처음 화면에서 시작해 주세요."),
    "MEMBER_ONLY": (403, "로그인이 필요한 기능이에요."),
    "INVALID_REQUEST": (422, "입력한 값을 다시 확인해 주세요."),
    "ANALYSIS_NOT_FOUND": (404, "분석 결과를 찾을 수 없어요."),
    "COMPARISON_NOT_FOUND": (404, "비교 기록을 찾을 수 없어요."),
    "DIARY_NOT_FOUND": (404, "다이어리 기록을 찾을 수 없어요."),
    "USAGE_LOG_NOT_FOUND": (404, "사용 기록을 찾을 수 없어요."),
    "ANALYSIS_FAILED": (500, "분석 중 문제가 생겼어요. 잠시 후 다시 시도해 주세요."),
}

ERROR_TEMPLATE = "common/components/error.html"


class AppError(Exception):
    """서비스에서 정해 둔 오류. `code`는 위 ERRORS에 있는 것만 쓴다."""

    def __init__(self, code: str, message: str | None = None, details: dict | None = None):
        if code not in ERRORS:
            raise ValueError(f"API 명세서 2-2에 없는 오류 코드: {code}")
        self.code = code
        self.status_code, default_message = ERRORS[code]
        self.message = message or default_message
        self.details = details  # ROUTINE_STEP_OCCUPIED에서만 씀 (API 명세서 4-6)
        super().__init__(self.message)


def _is_api(request: Request) -> bool:
    return request.url.path.startswith("/api/")


def _json(error: AppError) -> JSONResponse:
    body: dict = {"code": error.code, "message": error.message}
    if error.details is not None:
        body["details"] = error.details
    return JSONResponse(status_code=error.status_code, content={"error": body})


def _page(request: Request, error: AppError) -> Response:
    if error.code == "NO_USER":
        return RedirectResponse("/", status_code=303)
    if error.code == "MEMBER_ONLY":
        return RedirectResponse(f"/auth/login-guide?return_to={request.url.path}", status_code=303)
    if (FRONTEND_DIR / ERROR_TEMPLATE).exists():
        return templates.TemplateResponse(
            request,
            ERROR_TEMPLATE,
            {"code": error.code, "message": error.message},
            status_code=error.status_code,
        )
    # 공통 안내 화면(H 담당)이 아직 없을 때만 쓰는 임시 화면
    return HTMLResponse(f"<p>{error.message}</p>", status_code=error.status_code)


def register_error_handlers(app: FastAPI) -> None:
    """main.py에서 한 번 부른다."""

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> Response:
        return _json(exc) if _is_api(request) else _page(request, exc)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError) -> Response:
        # FastAPI 자동 검사 결과도 INVALID_REQUEST 모양으로 바꿔 보낸다 (API 명세서 2-2).
        error = AppError("INVALID_REQUEST")
        return _json(error) if _is_api(request) else _page(request, error)

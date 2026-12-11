"""화면 템플릿 설정 (공통규칙 4.1: 템플릿 폴더 기준은 `frontend/`).

`pages.py`에서 `templates.TemplateResponse(request, "features/vanity/vanity.html", {...})`처럼 쓴다.
main.py에 두면 pages.py가 main.py를 불러야 해서(순환), 여기에 한 번만 만든다.
"""

import html
import json

from fastapi import Request
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates

from backend.config import FRONTEND_DIR

templates = Jinja2Templates(directory=str(FRONTEND_DIR))


def render(request: Request, template: str, context: dict, status_code: int = 200) -> Response:
    """템플릿 그리기. H의 템플릿이 아직 없으면 넘길 값을 그대로 보여 주는 임시 화면 (개발 중 확인용)."""
    if (FRONTEND_DIR / template).exists():
        return templates.TemplateResponse(request, template, context, status_code=status_code)
    body = html.escape(json.dumps(context, ensure_ascii=False, indent=2, default=str))
    return HTMLResponse(
        f"<p>{html.escape(template)} 은 아직 만들어지지 않았어요. 템플릿에 넘길 값:</p><pre>{body}</pre>",
        status_code=status_code,
    )

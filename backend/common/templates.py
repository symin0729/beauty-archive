"""화면 템플릿 설정 (공통규칙 4.1: 템플릿 폴더 기준은 `frontend/`).

`pages.py`에서 `templates.TemplateResponse(request, "features/vanity/vanity.html", {...})`처럼 쓴다.
main.py에 두면 pages.py가 main.py를 불러야 해서(순환), 여기에 한 번만 만든다.
"""

from fastapi.templating import Jinja2Templates

from backend.config import FRONTEND_DIR

templates = Jinja2Templates(directory=str(FRONTEND_DIR))

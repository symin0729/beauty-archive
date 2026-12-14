"""개발용 화면 미리보기 (배포에서는 꺼짐).

API가 아직 없어도 H가 만든 템플릿을 **가짜 데이터**로 브라우저에서 볼 수 있게 한다.
- 화면 목록: http://127.0.0.1:8000/dev/preview
- 화면 하나: http://127.0.0.1:8000/dev/preview/vanity  (가짜 데이터 바꾸기: ?sample=empty)

가짜 데이터는 `backend/dev/samples/<화면>.json`(기본), `<화면>__<이름>.json`(다른 상태)이다.
JSON의 맨 위 값이 그대로 템플릿에 넘어간다. 이름은 API 명세서 5-2 "템플릿에 넘기는 값"과 같다.
`_`로 시작하는 키는 설명용이라 템플릿에 넘기지 않는다.
관리: M (가짜 데이터 모양은 API 명세서가 바뀌면 같이 고친다)
"""

import html
import json
from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from jinja2 import TemplateNotFound

from backend.common.templates import templates
from backend.config import FRONTEND_DIR

router = APIRouter(prefix="/dev/preview", include_in_schema=False)

SAMPLES_DIR = Path(__file__).resolve().parent / "samples"

# 화면 이름 → (화면 ID와 이름, 템플릿, 화면설계서 절)
SCREENS = {
    "start": ("S-00 서비스 시작", "features/profile/start.html", "8-1"),
    "privacy": ("S-00-2 개인정보 처리방침", "features/profile/privacy.html", "8-2"),
    "profile": ("S-00-1 프로필", "features/profile/profile.html", "8-3"),
    "vanity": ("S-01 내 화장대", "features/vanity/vanity.html", "8-4"),
    "add": ("넣을 루틴 고르기", "features/vanity/add.html", "8-7"),
    "search": ("S-01-1·S-03 제품 검색", "features/products/search.html", "8-6·8-9"),
    "confirm": ("공통 확인 화면", "common/components/confirm.html", "7-4"),
    "ingredients": ("성분 검색 (Should S9)", "features/ingredients/search.html", "H가 정함"),
    "ingredient": ("성분 상세 (Should S9)", "features/ingredients/detail.html", "H가 정함"),
}


def sample_names(screen: str) -> list[str]:
    """그 화면의 가짜 데이터 이름 목록. 기본은 'default'."""
    names = []
    if (SAMPLES_DIR / f"{screen}.json").exists():
        names.append("default")
    for path in sorted(SAMPLES_DIR.glob(f"{screen}__*.json")):
        names.append(path.stem.split("__", 1)[1])
    return names


def load_sample(screen: str, sample: str) -> dict:
    """가짜 데이터 JSON을 읽는다. `_`로 시작하는 설명 키는 뺀다."""
    filename = f"{screen}.json" if sample == "default" else f"{screen}__{sample}.json"
    data = json.loads((SAMPLES_DIR / filename).read_text(encoding="utf-8"))
    return {key: value for key, value in data.items() if not key.startswith("_")}


def _page(title: str, body: str, status_code: int = 200) -> HTMLResponse:
    """미리보기 안내용 아주 단순한 화면 (템플릿을 쓰지 않음)."""
    return HTMLResponse(
        f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(title)}</title>
<style>body{{font-family:sans-serif;max-width:640px;margin:24px auto;padding:0 16px;line-height:1.6}}
code,pre{{background:#f3f3f3;padding:2px 4px;border-radius:4px}}pre{{padding:12px;white-space:pre-wrap}}
.badge{{font-size:12px;padding:2px 6px;border-radius:6px;background:#eef2fa}}</style></head>
<body><p><a href="/dev/preview">← 미리보기 목록</a></p><h1>{html.escape(title)}</h1>{body}</body></html>""",
        status_code=status_code,
    )


@router.get("")
def preview_list():
    rows = []
    for screen, (name, template, section) in SCREENS.items():
        ready = (FRONTEND_DIR / template).exists()
        state = "템플릿 있음" if ready else "템플릿 아직 없음"
        links = " · ".join(
            f'<a href="/dev/preview/{screen}{"" if s == "default" else "?sample=" + s}">{s}</a>'
            for s in sample_names(screen)
        )
        rows.append(
            f"<li><b>{html.escape(name)}</b> <span class='badge'>{state}</span><br>"
            f"템플릿 <code>frontend/{template}</code> · 화면설계서 {section}<br>가짜 데이터: {links}</li>"
        )
    body = (
        "<p>개발용 화면입니다. 가짜 데이터로 템플릿을 보여 줍니다. 배포에서는 꺼집니다.</p>"
        f"<ul>{''.join(rows)}</ul>"
    )
    return _page("화면 미리보기", body)


@router.get("/{screen}")
def preview_screen(request: Request, screen: str, sample: str = "default"):
    if screen not in SCREENS:
        return _page("없는 화면", f"<p><code>{html.escape(screen)}</code> 화면은 미리보기 목록에 없어요.</p>", 404)
    name, template, section = SCREENS[screen]
    if sample not in sample_names(screen):
        return _page("없는 가짜 데이터", f"<p><code>{html.escape(sample)}</code> 가짜 데이터가 없어요.</p>", 404)

    context = load_sample(screen, sample)
    try:
        return templates.TemplateResponse(request, template, dict(context))
    except TemplateNotFound as error:
        missing = error.name or template
        return _page(
            name,
            f"<p>아직 템플릿이 없어요: <code>frontend/{html.escape(missing)}</code></p>"
            f"<p>화면설계서 {section}을 보고 이 파일을 만들면 여기에 바로 보여요.</p>"
            f"<p>템플릿에 넘어가는 값 (API 명세서 5-2):</p>"
            f"<pre>{html.escape(json.dumps(context, ensure_ascii=False, indent=2))}</pre>",
        )
    except Exception as error:  # 템플릿 문법 오류 등을 화면에 바로 보여 준다 (개발용)
        return _page(
            f"{name}: 템플릿 오류",
            f"<p>템플릿을 그리다가 오류가 났어요. 아래 문장을 AI에게 그대로 보여 주세요.</p>"
            f"<pre>{html.escape(type(error).__name__ + ': ' + str(error))}</pre>",
            500,
        )

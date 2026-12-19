"""Gemini 호출 (명세서 §5.4 v2.0): Google AI Studio 유료 API 키 + REST 직접 호출(httpx, 새 패키지 없음).

- 키는 서버 환경변수 GEMINI_API_KEY에만 둔다 (로컬은 ENV_FILE이 가리키는 외부 파일, 배포는 Vercel 환경변수).
- 모델은 GEMINI_MODEL (기본 gemini-3.5-flash-lite). 다른 모델로 승격·재시도하지 않는다.
- Gemini에는 사용자 번호·닉네임·대화 ID를 보내지 않는다. 질문 문장과 제품·성분 사실만 보낸다.
- 실패(키 없음·시간 초과·오류)는 GeminiError로 알리고, 부르는 쪽이 템플릿 답으로 바꾼다.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import httpx

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
DEFAULT_MODEL = "gemini-3.5-flash-lite"
TIMEOUT_SECONDS = 4.0  # 전체 5초 안에 템플릿으로 바꿀 여유 (§5.6)
PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompts"
MAX_FACTS_CHARS = 4000  # §5.4 컨텍스트 예산


class GeminiError(Exception):
    pass


@dataclass
class GeminiReply:
    text: str
    model: str
    token_in: int | None = None
    token_out: int | None = None


def api_key() -> str | None:
    key = (os.getenv("GEMINI_API_KEY") or "").strip()
    return key or None


def model_name() -> str:
    return (os.getenv("GEMINI_MODEL") or DEFAULT_MODEL).strip()


@lru_cache(maxsize=4)
def prompt(name: str) -> str:
    return (PROMPT_DIR / name).read_text(encoding="utf-8")


def _call(system: str, user: str, *, json_output: bool, max_tokens: int, model: str | None = None,
          client: httpx.Client | None = None) -> GeminiReply:
    key = api_key()
    if not key:
        raise GeminiError("no_api_key")
    model = model or model_name()
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {"temperature": 0.1, "topP": 0.8, "maxOutputTokens": max_tokens,
                             **({"responseMimeType": "application/json"} if json_output else {})},
        # 렌더링·라우팅 모두 외부 도구(검색 그라운딩·코드 실행) 없이 (공통규칙 1.2)
    }
    try:
        http = client or httpx.Client(timeout=TIMEOUT_SECONDS)
        try:
            res = http.post(API_URL.format(model=model), json=body,
                            headers={"x-goog-api-key": key, "Content-Type": "application/json"})
        finally:
            if client is None:
                http.close()
    except httpx.TimeoutException as e:
        raise GeminiError("timeout") from e
    except httpx.HTTPError as e:
        raise GeminiError("network") from e
    if res.status_code != 200:
        raise GeminiError(f"http_{res.status_code}")
    data = res.json()
    try:
        parts = data["candidates"][0]["content"]["parts"]
        text = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
    except (KeyError, IndexError, TypeError) as e:
        raise GeminiError("empty_reply") from e
    if not text:
        raise GeminiError("empty_reply")
    usage = data.get("usageMetadata") or {}
    return GeminiReply(text=text, model=data.get("modelVersion") or model,
                       token_in=usage.get("promptTokenCount"), token_out=usage.get("candidatesTokenCount"))


def _facts_block(facts: dict) -> str:
    text = json.dumps(facts, ensure_ascii=False)
    return text if len(text) <= MAX_FACTS_CHARS else text[:MAX_FACTS_CHARS] + "…(생략)"


def render(item: dict, message: str, **kw) -> GeminiReply:
    """2단계 렌더러: 도구 결과(facts) → 해요체 문장."""
    user = (
        f"<ANSWER_CLASS>{item.get('answer_class')}</ANSWER_CLASS>\n"
        f"<INTENT>{item.get('intent')}</INTENT>\n"
        f"<MUST_SAY>{json.dumps(item.get('must_say') or [], ensure_ascii=False)}</MUST_SAY>\n"
        f"<FACT_SHEET_JSON>\n{_facts_block(item.get('facts') or {})}\n</FACT_SHEET_JSON>\n"
        f"<REFERENCE_ANSWER>\n{item.get('answer', '')}\n</REFERENCE_ANSWER>\n"
        f"<USER_MESSAGE>{message}</USER_MESSAGE>"
    )
    return _call(prompt("system_render.md"), user, json_output=False, max_tokens=1024, **kw)


ROUTER_TOOLS = ("search_my_vanity", "get_product_ingredients", "compare_products", "navigate_to", "none")


def route(message: str, *, has_screen_product: bool, **kw) -> tuple[dict, GeminiReply]:
    """1단계 라우터: 키워드가 못 잡은 질문의 도구 고르기. {"tool", "args"}."""
    user = f"<HAS_SCREEN_PRODUCT>{str(has_screen_product).lower()}</HAS_SCREEN_PRODUCT>\n<USER_MESSAGE>{message}</USER_MESSAGE>"
    reply = _call(prompt("eve_tool_router.md"), user, json_output=True, max_tokens=512, **kw)
    try:
        choice = json.loads(reply.text)
    except json.JSONDecodeError as e:
        raise GeminiError("router_not_json") from e
    tool = choice.get("tool") if isinstance(choice, dict) else None
    if tool not in ROUTER_TOOLS:
        raise GeminiError("router_unknown_tool")
    args = choice.get("args") if isinstance(choice.get("args"), dict) else {}
    return {"tool": tool, "args": args}, reply

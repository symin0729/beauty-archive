"""이브 live 모드 (planning/11 §5.4 v2.0). 진짜 Gemini 대신 가짜 응답으로 흐름만 확인한다."""

from datetime import datetime

import httpx
import pytest

from backend.common.db import SessionLocal
from backend.features.chatbot import service
from backend.features.chatbot.llm import gemini_client, usage
from backend.features.chatbot.tools import search_my_vanity
from tests.real_db import requires_real_db

Q3 = "지루성 피부염이나 임산부가 써도 안전해?"
MUST = "질환·임신 중 사용 여부는 전문의·약사 또는 브랜드 고객센터로 확인해 주세요."


@pytest.fixture
def live(monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "live")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(usage, "allow_question", lambda db, uid: True)
    monkeypatch.setattr(usage, "count_call", lambda db: True)
    monkeypatch.setattr(search_my_vanity, "vanity_product_ids",
                        lambda db, uid: (list(search_my_vanity.DEMO_VANITY_PRODUCT_IDS), "user"))
    saved = []
    monkeypatch.setattr(service.output_guard, "save_violations", lambda db, **kw: saved.append(kw))
    db = SessionLocal()
    yield db, saved
    db.close()


def fake_render(monkeypatch, text):
    monkeypatch.setattr(gemini_client, "render",
                        lambda item, message, **kw: gemini_client.GeminiReply(text=text, model="gemini-test"))


@requires_real_db
def test_live_render_passes_guard_uses_gemini_text(live, monkeypatch):
    db, saved = live
    text = ("달바 비타 캡슐 세럼 나이아신아마이드 5퍼센트에는 향료가 표기돼 있고, 알레르기 유발 성분은 "
            f"시트랄, 리모넨, 헥실신남알, 리날룰 4개가 적혀 있어요. 레티놀 계열·살리실릭애씨드는 확인되지 않았어요. "
            f"이 부분은 이브가 판단할 수 없어요. {MUST}")
    fake_render(monkeypatch, text)
    body = service.answer(Q3, None, db=db, product_id=1095)
    assert body["mode"] == "live" and body["answer"] == text and body["model"] == "gemini-test" and saved == []


@requires_real_db
def test_live_render_failing_guard_falls_back_to_template_and_logs(live, monkeypatch):
    db, saved = live
    fake_render(monkeypatch, f"레티놀이 7개 들어 있어서 위험해요. {MUST}")
    body = service.answer(Q3, None, db=db, product_id=1095)
    assert body["mode"] == "template" and "4개 표기" in body["answer"]
    v = saved[0]["violations"]
    assert "banned:위험" in v and "unknown_number:7" in v and "unknown_ingredient:레티놀" in v
    assert saved[0]["intent"] == "sensitive_check" and "user_id" not in saved[0]


@requires_real_db
def test_live_without_key_or_over_limit_is_template(live, monkeypatch):
    db, _ = live
    monkeypatch.delenv("GEMINI_API_KEY")
    assert service.answer(Q3, None, db=db, product_id=1095)["mode"] == "template"
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(usage, "allow_question", lambda db, uid: False)
    assert service.answer(Q3, None, db=db, product_id=1095)["mode"] == "template"


@requires_real_db
def test_live_gemini_error_is_template(live, monkeypatch):
    db, _ = live

    def boom(item, message, **kw):
        raise gemini_client.GeminiError("timeout")
    monkeypatch.setattr(gemini_client, "render", boom)
    assert service.answer(Q3, None, db=db, product_id=1095)["mode"] == "template"


@requires_real_db
def test_live_router_handles_question_keywords_missed(live, monkeypatch):
    """라우팅 A: 키워드가 못 잡은 질문은 Gemini가 도구를 고르고, 계산은 우리 도구가 한다."""
    db, _ = live
    calls = []

    def fake_route(message, **kw):
        calls.append(message)
        return {"tool": "search_my_vanity", "args": {"ingredient": "나이아신아마이드"}}, \
            gemini_client.GeminiReply(text="{}", model="gemini-test")
    monkeypatch.setattr(gemini_client, "route", fake_route)
    fake_render(monkeypatch, "가짜 문장 99개")  # 검사 실패 → 템플릿
    body = service.answer("요즘 톤이 칙칙한데 미백 쪽 비타민B3 계열 든 제품 내 거 중에 있나?", None, db=db)
    assert calls and body["facts"]["matched_products"] == 6 and body["mode"] == "template"


@requires_real_db
def test_live_router_out_of_scope_and_keyword_questions_skip_router(live, monkeypatch):
    db, _ = live
    monkeypatch.setattr(gemini_client, "route", lambda m, **kw: (
        {"tool": "none", "args": {}}, gemini_client.GeminiReply(text="{}", model="gemini-test")))
    body = service.answer("오늘 날씨 어때?", None, db=db)
    assert body["intent"] == "out_of_scope" and body["actions"] == []

    def no_route(*a, **kw):
        raise AssertionError("키워드로 잡히는 질문은 라우터를 부르지 않아야 해요")
    monkeypatch.setattr(gemini_client, "route", no_route)
    nav = service.answer("루틴 분석 어디서 봐?", None, db=db)
    assert nav["intent"] == "navigation" and nav["mode"] == "template"  # 위치 안내는 문장화도 안 함


def _client_with(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_gemini_rest_call_shape_and_errors(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k-123")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.8-flash")
    seen = {}

    def ok(request):
        seen["url"], seen["key"], seen["body"] = str(request.url), request.headers["x-goog-api-key"], request.read()
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [
            {"text": "생각", "thought": True}, {"text": "답이에요."}]}}],
            "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 3}, "modelVersion": "gemini-3.8-flash"})
    r = gemini_client.render({"answer_class": "factual", "facts": {"a": 1}}, "질문", client=_client_with(ok))
    assert r.text == "답이에요." and r.model == "gemini-3.8-flash" and r.token_in == 10
    assert "models/gemini-3.8-flash:generateContent" in seen["url"] and seen["key"] == "k-123"
    assert b"user_id" not in seen["body"]

    for status in (429, 500):
        with pytest.raises(gemini_client.GeminiError, match=f"http_{status}"):
            gemini_client.render({}, "q", client=_client_with(lambda req, s=status: httpx.Response(s)))

    def slow(request):
        raise httpx.ReadTimeout("slow")
    with pytest.raises(gemini_client.GeminiError, match="timeout"):
        gemini_client.render({}, "q", client=_client_with(slow))

    def bad_json(request):
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "not json"}]}}]})
    with pytest.raises(gemini_client.GeminiError, match="router_not_json"):
        gemini_client.route("q", has_screen_product=False, client=_client_with(bad_json))

    monkeypatch.delenv("GEMINI_API_KEY")
    with pytest.raises(gemini_client.GeminiError, match="no_api_key"):
        gemini_client.render({}, "q")


def test_usage_limits_per_user_minute_and_daily(db_session, monkeypatch):
    monkeypatch.setenv("EVE_USER_PER_MINUTE", "10")
    monkeypatch.setenv("LLM_DAILY_LIMIT", "3")
    db = db_session()
    now = datetime(2026, 12, 19, 14, 0, tzinfo=usage.KST)
    assert all(usage.allow_question(db, 7, now) for _ in range(10))
    assert not usage.allow_question(db, 7, now)  # 11번째
    assert usage.allow_question(db, 8, now)  # 다른 사람은 따로
    assert [usage.count_call(db, now) for _ in range(4)] == [True, True, True, False]
    assert not usage.allow_question(db, 9, now)  # 하루 상한
    rows = db.execute(usage.text("SELECT bucket FROM chat_usage_counter")).scalars().all()
    assert not any(":7:" in b or ":8:" in b for b in rows)  # 사용자 번호는 해시로만

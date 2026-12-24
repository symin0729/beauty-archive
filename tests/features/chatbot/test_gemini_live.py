"""이브 live 모드 (planning/11 §5.4 v2.0). 진짜 Gemini 대신 가짜 응답으로 흐름만 확인한다."""

from datetime import datetime

import httpx
import pytest

from backend.common.db import SessionLocal
from backend.features.chatbot import service
from backend.features.chatbot.llm import gemini_client, usage
from backend.features.chatbot.tools import search_my_vanity
from tests.real_db import requires_real_db

Q3 = "지루성 피부염이나 임산부도 써도 돼?"
MUST = "질환·임신 중 사용 여부는 전문의·약사 또는 브랜드 고객센터로 확인해 주세요."


@pytest.fixture(autouse=True)
def clear_generation_env(monkeypatch):
    """개인 환경변수와 관계없이 기본 설정을 검사해요."""
    monkeypatch.delenv("GEMINI_THINKING_LEVEL", raising=False)
    monkeypatch.delenv("GEMINI_TEMPERATURE", raising=False)


def test_generation_env_applies_to_backend_request(monkeypatch):
    import json
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    monkeypatch.setenv("GEMINI_THINKING_LEVEL", " low ")
    monkeypatch.setenv("GEMINI_TEMPERATURE", "0.25")
    seen = []

    def handle(request):
        seen.append(json.loads(request.read())["generationConfig"])
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "답이에요."}]}}]})

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        gemini_client.render({}, "질문", client=client)
        gemini_client.render({}, "질문", client=client, thinking_level="MINIMAL")
    assert [c["thinkingConfig"]["thinkingLevel"] for c in seen] == ["LOW", "MINIMAL"]
    assert all(c["temperature"] == 0.25 for c in seen)


@pytest.mark.parametrize("name,value,error", [
    ("GEMINI_TEMPERATURE", "abc", "invalid_temperature"),
    ("GEMINI_TEMPERATURE", "nan", "invalid_temperature"),
    ("GEMINI_TEMPERATURE", "inf", "invalid_temperature"),
    ("GEMINI_TEMPERATURE", "-0.1", "invalid_temperature"),
    ("GEMINI_TEMPERATURE", "2.1", "invalid_temperature"),
    ("GEMINI_THINKING_LEVEL", "UNKNOWN", "unsupported_thinking_level"),
])
def test_invalid_generation_env_does_not_call_api(monkeypatch, name, value, error):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    monkeypatch.setenv(name, value)

    def handle(request):
        pytest.fail("설정이 잘못됐을 때는 외부 API를 호출하지 않아요.")

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        with pytest.raises(gemini_client.GeminiError, match=error):
            gemini_client.render({}, "질문", client=client)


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
    # 15 보고서 8-2: 주의 답의 목록은 목록으로 둬야 통과해요(목록을 한 문단으로 합치면 규칙 답으로 바뀌어요).
    text = (service.caution_intro(Q3) + "\n\n보고 있는 달바 비타 캡슐 세럼 나이아신아마이드 5퍼센트의 전성분 기준이에요.\n\n"
            "• 향료: 표기돼 있어요\n• 알레르기 유발 성분: 4개 표기 (시트랄, 리모넨, 헥실신남알, 리날룰)\n"
            "• 레티놀 계열·살리실릭애씨드: 확인되지 않았어요\n\n"
            f"{service.ALLERGEN_LIMIT} 이 부분은 이브가 판단할 수 없어요. {MUST}")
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
    body = service.answer("Niacinamide 든 제품 내 거 중에 있나?", None, db=db)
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


@requires_real_db
@pytest.mark.parametrize("message,key,place,url", [
    ("내가 담아둔 제품들 다시 보고 싶어", "my_vanity", "내 화장대 화면", "/vanity"),
    ("루틴 점검은 어디 들어가면 돼?", "routine_analysis", "통합 분석 화면", "/analysis"),
    ("새로 산 크림 넣으려면 어떻게 해?", "search", "검색 화면", "/search?purpose=vanity"),
])
def test_live_router_navigation_answer_names_the_screen(live, monkeypatch, message, key, place, url):
    """33·34·39번: 라우터가 고른 이동도 문장만 보고 어느 화면인지 알 수 있어요."""
    db, _ = live
    monkeypatch.setattr(gemini_client, "route", lambda m, **kw: (
        {"tool": "navigate_to", "args": {"key": key}}, gemini_client.GeminiReply(text="{}", model="gemini-test")))
    body = service.answer(message, None, db=db)
    assert body["intent"] == "navigation" and place in body["answer"]
    assert "아래 버튼" not in body["answer"] and [a["url"] for a in body["actions"]] == [url]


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


@pytest.mark.parametrize("message", [
    "일본산 원료 있나요?",
    "함량 정확히 몇 %예요?",
    "임상으로 효과 입증됐나요?",
    "캡슐이 피부에 흡수되나요?",
])
def test_unanswerable_router_choice_skips_product_tools_and_render(message, db_session, monkeypatch):
    """none 응답이면 제품 화면이 있어도 사실 조회·문장화 없이 확인 불가로 안내해요.

    실제 모델의 선택 정확도는 유료 재시험에서 따로 확인해요.
    """
    # 프리룰과 별개로 라우터가 none을 고른 뒤의 처리 경로를 검증해요.
    monkeypatch.setattr(service, "keyword_item", lambda *a: None)
    monkeypatch.setenv("CHATBOT_MODE", "live")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(usage, "allow_question", lambda db, uid: True)
    monkeypatch.setattr(usage, "count_call", lambda db: True)
    real_route = gemini_client.route
    seen = []

    def handle(request):
        seen.append(request.read())
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [
            {"text": '{"tool":"none","args":{}}'}]}}]})

    def route(question, **kwargs):
        return real_route(question, client=_client_with(handle), **kwargs)

    def unexpected(*args, **kwargs):
        raise AssertionError("확인 불가 질문에서 제품 조회·문장화를 호출했어요")

    monkeypatch.setattr(gemini_client, "route", route)
    monkeypatch.setattr(gemini_client, "render", unexpected)
    monkeypatch.setattr(service, "product_question_item", unexpected)
    db = db_session()
    body = service.answer(message, None, db=db, product_id=1095)
    assert len(seen) == 1
    assert body["answer_class"] == "cannot_confirm"
    assert body["intent"] == "out_of_scope"
    assert body["mode"] == "template"
    assert body["facts"] == {} and body["actions"] == []


@pytest.mark.parametrize("message", [
    "모낭염 있는데 써도 돼요?",
    "이거 레티놀이랑 같이 써도 돼?",
    "여드름 피부인데 이거 쓰면 트러블 나?",
    "이거 피부 예민한 사람이 써도 돼?",
    "민감한 피부에 발라도 괜찮아?",
    "애기 가진 사람도 이거 발라도 되나요?",
    "피부가 잘 뒤집어지는 편인데 이거 발라도 될까?",
    "아이를 가진 사람이 사용해도 돼요?",
    "피부가 쉽게 뒤집어지는데 써도 괜찮아?",
])
def test_sensitive_questions_keep_expert_notice(message, db_session, monkeypatch):
    """질환·사용 판단 질문은 템플릿에서도 판단을 피하고 전문가 안내를 넣어요."""
    monkeypatch.setenv("CHATBOT_MODE", "template")
    monkeypatch.setattr(service.get_product_ingredients, "resolve", lambda *a: {"product_id": 1, "source": "screen"})
    monkeypatch.setattr(service.get_product_ingredients, "run", lambda *a: {
        "ok": True, "found": True, "product": {"product_id": 1, "name": "테스트용 가짜 제품"},
        "fragrance": {"status": "not_listed"}, "allergens": [], "retinoid_names": [],
        "salicylic_listed": False, "unconfirmed": 0,
    })
    body = service.answer(message, None, db=db_session(), product_id=1)
    assert body["answer_class"] == "caution" and body["intent"] == "sensitive_check"
    assert service.MUST_SAY in body["answer"] and service.MUST_SAY in body["must_say"]
    assert "판단할 수 없어요" in body["answer"]
    result = service.output_guard.validate_output(body["answer"], answer_class=body["answer_class"],
        facts=body["facts"], must_say=body["must_say"], limits=body["limits"])
    assert result.ok, result.violations


@pytest.mark.parametrize("message", [
    "레티놀 성분 있어?", "여드름 기능성 있나요?", "민감성 제품 향료 표기 알려줘",
    "아기 로션에 향료 있어?", "피부가 잘 뒤집어지는 편인데 향료 표기 알려줘",
    "아이를 가진 사람의 제품 성분 목록 알려줘",
])
def test_factual_ingredient_questions_are_not_usage_judgments(message):
    assert not service.is_sensitive_question(message)


def test_english_ingredient_search_uses_same_ids_and_product_order(db_session, monkeypatch):
    """가짜 DB에서 영문·한글 조회 결과가 같고 |로 나눈 영문명도 검색돼요."""
    from sqlalchemy import text
    db = db_session()
    db.execute(text("INSERT INTO ingredient (ingredient_id,standard_name,english_name,aliases) "
                    "VALUES (1,'나이아신아마이드','Niacinamide|Nicotinamide',NULL), "
                    "(2,'테스트 성분',NULL,'가짜 별칭')"))
    db.execute(text("INSERT INTO product (product_id,goods_no,product_name,brand,category,functional_check_status) "
                    "VALUES (1,'fake-eve-1','테스트용 가짜 세럼','가짜 브랜드','ampoule','unconfirmed')"))
    db.execute(text("INSERT INTO product_ingredient VALUES (1,3,'나이아신아마이드',1,'mapped')"))
    monkeypatch.setattr(search_my_vanity, "vanity_product_ids", lambda db, uid: ([1], "user"))
    korean = search_my_vanity.run(db, None, "나이아신아마이드")
    for spelling in ("Niacinamide", "NIACINAMIDE", "nicotinamide"):
        result = search_my_vanity.run(db, None, spelling)
        assert result["ok"] and result["ingredient"]["ingredient_id"] == 1
        assert result["results"] == korean["results"]
        assert result["matched_products"] == 1 and result["results"][0]["order"] == 3
        assert search_my_vanity.find_ingredient_in_text(db, f"{spelling} 들어간 거 있어?")[1] == "나이아신아마이드"
    assert search_my_vanity.run(db, None, "없는성분")["error_code"] == "INGREDIENT_UNRESOLVED"
    assert search_my_vanity.load_ingredient_names(db)["가짜별칭"][0] == 2


@pytest.mark.parametrize("model,level", [
    ("gemini-3.5-flash-lite", "MINIMAL"), ("gemini-3.8-flash", "LOW"),
])
def test_gemini_latency_settings_and_shared_remaining_budget(monkeypatch, model, level):
    """라우팅에 3초를 쓰면 문장화 요청은 남은 1초만 기다려요."""
    import json
    clock = [0.0]
    seen = []
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", model)
    monkeypatch.setattr(gemini_client.time, "perf_counter", lambda: clock[0])

    def handle(request):
        seen.append((json.loads(request.read()), request.extensions["timeout"]))
        clock[0] += 3.0 if len(seen) == 1 else 0.5
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "답이에요."}]}}]})

    with _client_with(handle) as client:
        gemini_client.render({}, "첫 호출", client=client, deadline=4.0)
        gemini_client.render({}, "두 번째 호출", client=client, deadline=4.0)
        clock[0] = 4.0
        with pytest.raises(gemini_client.GeminiError, match="timeout"):
            gemini_client.render({}, "예산 소진", client=client, deadline=4.0)
    assert len(seen) == 2
    assert seen[0][0]["generationConfig"]["thinkingConfig"]["thinkingLevel"] == level
    assert seen[0][1]["read"] == 4.0 and seen[1][1]["read"] == 1.0


def test_late_gemini_response_is_not_used(monkeypatch):
    clock = [0.0]
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(gemini_client.time, "perf_counter", lambda: clock[0])

    def late(request):
        clock[0] = 5.0
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "늦은 답이에요."}]}}]})

    with _client_with(late) as client, pytest.raises(gemini_client.GeminiError, match="timeout"):
        gemini_client.render({}, "질문", client=client, deadline=4.0)


@pytest.mark.parametrize("elapsed,expect_mode", [(3.0, "live"), (4.1, "template")])
def test_answer_shares_deadline_and_skips_render_after_budget(db_session, monkeypatch, elapsed, expect_mode):
    """도구 계산 뒤 예산이 없으면 추가 호출·사용량 집계 없이 코드 답을 반환해요."""
    clock = [0.0]
    deadlines, calls = [], []
    item = {"answer": "확인했어요.", "answer_class": "factual", "intent": "product_ingredients", "facts": {}}
    monkeypatch.setattr(service.time, "perf_counter", lambda: clock[0])
    monkeypatch.setenv("CHATBOT_MODE", "live")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(service, "keyword_item", lambda *a: None)
    monkeypatch.setattr(usage, "allow_question", lambda *a: True)
    monkeypatch.setattr(usage, "count_call", lambda *a: calls.append("count") or True)

    def route(message, **kwargs):
        deadlines.append(kwargs["deadline"])
        return {"tool": "get_product_ingredients", "args": {}}, gemini_client.GeminiReply("{}", "fake-model")

    def product(*args):
        clock[0] = elapsed
        return item

    def render(item, message, **kwargs):
        deadlines.append(kwargs["deadline"])
        return gemini_client.GeminiReply("확인했어요.", "fake-model")

    monkeypatch.setattr(gemini_client, "route", route)
    monkeypatch.setattr(service, "product_question_item", product)
    monkeypatch.setattr(gemini_client, "render", render)
    body = service.answer("말투가 다른 질문", None, db=db_session(), product_id=1)
    assert body["mode"] == expect_mode
    assert deadlines == ([4.0, 4.0] if expect_mode == "live" else [4.0])
    assert len(calls) == (2 if expect_mode == "live" else 1)
    if expect_mode == "template":
        assert body["answer"] == item["answer"]


@pytest.mark.parametrize("message", [
    "일본산 원료 있나요?", "원료 원산지가 어디야?", "이 성분은 어느 나라에서 왔어?",
    "임상으로 효과 입증됐나요?", "임상시험 결과 알려줘", "효과가 증명됐어요?",
    "캡슐이 피부에 흡수되나요?", "피부 깊이 침투되나요?", "이거 흡수돼요?",
    "함량 정확히 몇 %예요?", "성분 농도가 몇 퍼센트예요?", "전성분 순서로 농도를 계산해 줘",
])
@pytest.mark.parametrize("mode", ["template", "live"])
def test_unconfirmable_prerule_skips_model_and_product_lookup(message, mode, db_session, monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", mode)
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(usage, "allow_question", lambda *a: True)

    def unexpected(*a, **kw):
        raise AssertionError("확인 불가 프리룰에서는 모델·제품 조회·호출 집계를 하지 않아야 해요")

    monkeypatch.setattr(gemini_client, "route", unexpected)
    monkeypatch.setattr(gemini_client, "render", unexpected)
    monkeypatch.setattr(usage, "count_call", unexpected)
    monkeypatch.setattr(service, "product_question_item", unexpected)
    monkeypatch.setattr(service, "_compare_flow", unexpected)
    # 비교·제품 선택 맥락이 있어도 확인할 수 없는 사실을 조회로 바꾸지 않아요.
    body = service.answer(message, None, db=db_session(), product_id=1095,
                          compare_product_id=1775, target_product_id=1095)
    assert body["answer_class"] == "cannot_confirm" and body["mode"] == "template"
    assert body["model"] is None and body["facts"] == {}
    # 흡수·캡슐 질문만 보고 있는 제품의 상세 버튼 1개를 더해요(15 보고서 14번 C안). 제품 조회는 하지 않아요.
    absorption = body["answer"].startswith(service.ABSORPTION_ANSWER)
    assert [a["url"] for a in body["actions"]] == (["/products/1095"] if absorption else [])
    assert "확인할 수 없어요" in body["answer"]
    # 함량 질문의 1%는 법령 표시 기준 필수 문장에서만 허용해요(15 보고서 12번).
    assert service.output_guard.validate_output(body["answer"], answer_class="cannot_confirm", facts={},
                                                must_say=body.get("must_say") or []).ok


@pytest.mark.parametrize("message", [
    "레티놀 들어 있어?", "기능성 확인 상태가 뭐예요?", "제품에 적힌 5%가 뭐야?",
    "제품에 표시된 함량 5%가 무슨 뜻이야?", "향료 함량이 표시돼 있어?",
    "일본산 제품 향료 있어?", "흡수 세럼에 실리콘 있나요?", "임상 세럼 향료 표기 알려줘",
])
def test_unconfirmable_prerule_does_not_block_factual_or_label_questions(message):
    assert service.unconfirmable_item(message) is None


@pytest.fixture
def name_db(db_session):
    from sqlalchemy import text
    db = db_session()
    db.execute(text("INSERT INTO ingredient (ingredient_id,standard_name,english_name) VALUES "
                    "(1,'나이아신아마이드','Niacinamide'),(2,'나이아신','Niacin'),"
                    "(3,'알부틴','Arbutin'),(4,'글리세린','Glycerin')"))
    yield db
    db.close()


def test_ingredient_boundaries_do_not_confirm_typos_or_derivatives(name_db):
    for question in ("나이아신마이드 있는 제품 찾아줘", "알파알부틴 든 제품", "폴리글리세린 있어?", "Niacinamidex 들어간 거"):
        assert search_my_vanity.find_ingredient_in_text(name_db, question) is None
    for question in ("내 화장대에 나이아신아마이드 든 거", "나이아신아마이드들은거", "Niacinamide 들어간 거"):
        assert search_my_vanity.find_ingredient_in_text(name_db, question)[0] == 1
    assert search_my_vanity.find_ingredient_in_text(name_db, "나이아신 있는 거")[0] == 2


def test_router_cannot_silently_correct_user_ingredient(name_db, monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "live")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(usage, "allow_question", lambda *a: True)
    monkeypatch.setattr(usage, "count_call", lambda *a: True)
    monkeypatch.setattr(gemini_client, "route", lambda *a, **kw: (
        {"tool": "search_my_vanity", "args": {"ingredient": "나이아신아마이드"}},
        gemini_client.GeminiReply("{}", "fake-model")))

    def unexpected(*a, **kw):
        raise AssertionError("사용자가 확인하지 않은 성분을 조회하거나 답변을 생성했어요")

    monkeypatch.setattr(search_my_vanity, "run", unexpected)
    monkeypatch.setattr(gemini_client, "render", unexpected)
    body = service.answer("나이아신마이드 있는 제품 찾아줘", None, db=name_db)
    assert body["answer_class"] == "ask_back" and "matched_products" not in body["facts"]
    assert "나이아신아마이드" in body["facts"]["candidates"]
    assert "나이아신아마이드" in body["answer"] and "0개" not in body["answer"]


@pytest.mark.parametrize("question", ["몇 번째 성분이에요?", "이 성분 역할이 뭐예요?"])
def test_missing_ingredient_is_asked_back(question, name_db, monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "template")
    body = service.answer(question, None, db=name_db, product_id=1)
    assert body["answer_class"] == "ask_back" and "성분" in body["answer"]
    assert body["facts"] == {}


def test_missing_purpose_data_is_not_replaced_with_product_summary(name_db, monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "template")
    body = service.answer("나이아신아마이드 역할이 뭐예요?", None, db=name_db, product_id=1)
    assert body["answer_class"] == "factual" and "나이아신아마이드" in body["answer"]


def test_named_ingredient_order_comes_from_db(name_db, monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "template")
    monkeypatch.setattr(service.get_product_ingredients, "resolve", lambda *a: {"product_id": 1})
    monkeypatch.setattr(service.get_product_ingredients, "run", lambda *a: {
        "ok": True, "found": True, "ingredients": [{"ingredient_id": 1, "order": 4}],
    })
    body = service.answer("나이아신아마이드 몇 번째 성분이에요?", None, db=name_db, product_id=1)
    assert body["answer_class"] == "factual" and body["facts"]["orders"] == [4]
    assert "4번째" in body["answer"] and "확정할 수 없어요" in body["answer"]
    assert service.output_guard.validate_output(body["answer"], answer_class="factual", facts=body["facts"], must_say=body["must_say"]).ok


@pytest.mark.parametrize("status", ["registered", "unconfirmed", "not_registered"])
def test_functional_status_and_allergen_notice_are_required(status):
    facts = {"product": {"name": "가짜 제품", "product_id": 1}, "fragrance": {"status": "not_listed"},
        "allergens": [], "functional_tags": [], "functional_check_status": status,
        "functional_checked_at": "2026-12-19", "unconfirmed": 0}
    functional = service.product_facts_item(facts, "기능성 있나요?")
    assert "확인 상태" in functional["answer"] and "2026-12-19" in functional["answer"]
    assert len(functional["must_say"]) == 4
    assert "가짜 제품의 전성분 기준이에요." in functional["must_say"]
    missing = service.output_guard.validate_output("등록 정보를 확인해 주세요.", answer_class="factual", facts={}, must_say=functional["must_say"])
    assert any(v.startswith("missing_must_say:") for v in missing.violations)
    allergens = service.product_facts_item(facts, "향료 표기와 알레르기 확인해줘")
    assert service.ALLERGEN_LIMIT in allergens["answer"] and service.ALLERGEN_LIMIT in allergens["must_say"]


@pytest.mark.parametrize("prefix", ["안녕하세요, 이브예요. ", "안녕하세요! 뷰티 아카이브의 성분 안내 도우미 이브입니다.\n", ""])
def test_render_cleanup_preserves_facts_and_mandatory_notices(prefix, monkeypatch):
    monkeypatch.setattr(usage, "count_call", lambda *a: True)
    monkeypatch.setattr(search_my_vanity, "load_ingredient_names", lambda *a: {})
    monkeypatch.setattr(service, "asked_ingredients", lambda *a: [])
    item = {"answer": "코드 답변이에요.", "answer_class": "factual", "intent": "product_ingredients",
            "facts": {"functional_checked_at": "2026-12-08"},
            "must_say": ["기능성 확인 기준일: 2026-12-08", service.ALLERGEN_LIMIT]}
    actual = "기능성 확인 기준일: 2026-12-08\n" + service.ALLERGEN_LIMIT
    monkeypatch.setattr(gemini_client, "render", lambda *a, **kw: gemini_client.GeminiReply(prefix + actual, "fake-model"))
    result, mode, _ = service.live_render(item, "질문", object(), None)
    assert mode == "live" and result["answer"] == actual
    assert all(phrase in result["answer"] for phrase in item["must_say"])


@pytest.mark.parametrize("reply,expected_violation", [
    ("공식 자료로 확인한 내용이에요. ", "unsupported_source_claim"),
    ("안녕하세요, 이브예요.", "empty_answer"),
])
def test_bad_source_or_intro_only_reply_falls_back_to_code(reply, expected_violation, monkeypatch):
    monkeypatch.setattr(usage, "count_call", lambda *a: True)
    monkeypatch.setattr(search_my_vanity, "load_ingredient_names", lambda *a: {})
    monkeypatch.setattr(service, "asked_ingredients", lambda *a: [])
    saved = []
    monkeypatch.setattr(service.output_guard, "save_violations", lambda db, **kw: saved.extend(kw["violations"]))
    item = {"answer": "등록된 전성분 기준으로 안내해요.", "answer_class": "factual", "intent": "product_ingredients", "facts": {}}
    monkeypatch.setattr(gemini_client, "render", lambda *a, **kw: gemini_client.GeminiReply(reply, "fake-model"))
    result, mode, _ = service.live_render(item, "질문", object(), None)
    assert mode == "template" and result["answer"] == item["answer"]
    assert expected_violation in saved


def test_thinking_override_is_per_call_and_usage_metadata_is_kept(monkeypatch):
    import json
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    levels = []

    def handle(request):
        levels.append(json.loads(request.read())["generationConfig"]["thinkingConfig"]["thinkingLevel"])
        return httpx.Response(200, json={"candidates":[{"content":{"parts":[{"text":"답이에요."}]}}],
            "usageMetadata":{"promptTokenCount":10,"candidatesTokenCount":3,"thoughtsTokenCount":5,
                             "cachedContentTokenCount":2,"totalTokenCount":18}})

    with _client_with(handle) as client:
        reply = gemini_client.render({}, "질문", client=client, thinking_level="LOW")
        gemini_client.render({}, "질문", client=client)
        with pytest.raises(gemini_client.GeminiError, match="unsupported_thinking_level"):
            gemini_client.render({}, "질문", client=client, model="gemini-3.8-flash", thinking_level="MINIMAL")
    assert levels == ["LOW", "MINIMAL"]
    assert (reply.token_in,reply.token_out,reply.token_thoughts,reply.token_cached,reply.token_total)==(10,3,5,2,18)


def test_eval_variants_keep_separate_labels_and_restore_runtime(monkeypatch):
    from tools.eve_eval import run_eval
    monkeypatch.setenv("CHATBOT_MODE", "template")
    monkeypatch.setenv("GEMINI_MODEL", "before-test")
    monkeypatch.setattr(service, "keyword_item", lambda *a, **kw: None)
    seen = []

    def fake_call(*a, **kw):
        seen.append(kw["thinking_level"])
        return gemini_client.GeminiReply('{"tool":"none","args":{}}', "gemini-3.5-flash-lite", token_thoughts=2)

    monkeypatch.setattr(gemini_client, "_call", fake_call)

    def answer(message, *args, **kwargs):
        service.keyword_item(message)
        gemini_client.route(message, has_screen_product=True)
        return {"mode":"template","answer_class":"cannot_confirm","intent":"out_of_scope","answer":"확인할 수 없어요."}

    monkeypatch.setattr(service, "answer", answer)
    monkeypatch.setattr(run_eval.time, "sleep", lambda *a: None)
    class FakeSession:
        def close(self):
            pass
    monkeypatch.setattr(run_eval, "SessionLocal", FakeSession)
    original = (usage.allow_question,usage.count_call,search_my_vanity.vanity_product_ids,service.output_guard.save_violations,
                service.keyword_item,gemini_client._call,gemini_client.route)
    item = next(i for i in run_eval.load_items()[0] if i["id"]==11)
    for level in ("MINIMAL","LOW"):
        rows = run_eval.run_model("gemini-3.5-flash-lite", [item], thinking_level=level)
        assert rows[0]["model"].endswith("__"+level.lower())
        assert rows[0]["api_calls"][0]["token_thoughts"] == 2
        assert rows[0]["thinking_level"]==level and rows[0]["temperature"]==0.1
        assert (usage.allow_question,usage.count_call,search_my_vanity.vanity_product_ids,service.output_guard.save_violations,
                service.keyword_item,gemini_client._call,gemini_client.route)==original
    assert seen == ["MINIMAL","LOW"]
    import os
    assert os.environ["CHATBOT_MODE"]=="template" and os.environ["GEMINI_MODEL"]=="before-test"


# 12-21: 후속 질문 "그거 내 화장대에 있어?" — 앞 대화에서 확인된 성분만 받아요
def _route_to(ingredient):
    return lambda m, **kw: ({"tool": "search_my_vanity", "args": {"ingredient": ingredient}},
                            gemini_client.GeminiReply(text="{}", model="gemini-test"))


@requires_real_db
def test_follow_up_uses_ingredient_from_history(live, monkeypatch):
    db, _ = live
    monkeypatch.setattr(gemini_client, "route", _route_to("나이아신아마이드"))
    fake_render(monkeypatch, "가짜 문장 99개")  # 검사 실패 → 템플릿 답
    history = [{"role": "user", "text": "나이아신아마이드가 뭐야?"}, {"role": "assistant", "text": "피부 톤을 …"}]
    body = service.answer("그거 내 화장대에 있어?", None, db=db, history=history)
    assert body["facts"]["matched_products"] == 6
    assert body["answer"].startswith("앞에서 말씀하신 나이아신아마이드로 찾아봤어요.")


@requires_real_db
def test_follow_up_rejects_ingredient_not_in_history(live, monkeypatch):
    db, _ = live
    monkeypatch.setattr(gemini_client, "route", _route_to("레티놀"))  # 모델이 앞 대화와 다른 성분을 고름
    history = [{"role": "user", "text": "나이아신아마이드가 뭐야?"}]
    body = service.answer("그거 내 화장대에 있어?", None, db=db, history=history)
    assert body["answer_class"] == "ask_back" and "matched_products" not in body["facts"]


@requires_real_db
def test_follow_up_asks_back_when_two_ingredients(live, monkeypatch):
    db, _ = live
    monkeypatch.setattr(gemini_client, "route", _route_to("판테놀"))
    history = [{"role": "user", "text": "나이아신아마이드랑 판테놀 차이가 뭐야?"}]
    body = service.answer("그거 내 화장대에 있어?", None, db=db, history=history)
    assert body["answer_class"] == "ask_back"
    assert "나이아신아마이드" in body["answer"] and "판테놀" in body["answer"]


@requires_real_db
def test_follow_up_without_history_keeps_asking(live, monkeypatch):
    db, _ = live
    monkeypatch.setattr(gemini_client, "route", _route_to("나이아신아마이드"))
    body = service.answer("그거 내 화장대에 있어?", None, db=db, history=[])
    assert body["answer_class"] == "ask_back"

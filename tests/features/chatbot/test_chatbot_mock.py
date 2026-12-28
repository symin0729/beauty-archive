"""이브 챗봇 1단계(mock) API 확인 (planning/10 §5.2)."""

from fastapi.testclient import TestClient

from main import app
from tests.real_db import requires_real_db

client = TestClient(app)


def test_health_reports_mock_mode(monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "mock")
    body = client.get("/api/health").json()
    assert body["ok"] is True
    assert body["chatbot_mode"] == "mock"


def test_q1_q2_q3_return_demo8_answers(monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "mock")
    q1 = client.post("/api/eve/chat", json={"message": "내 화장대에 나이아신아마이드 든 거 찾아줘"}).json()
    assert q1["facts"]["matched_products"] == 6 and q1["mode"] == "mock"
    q2 = client.post("/api/chat", json={"message": "이 앰플이랑 내 화장대 앰플 뭐가 겹쳐?"}).json()
    assert q2["facts"]["shared_count"] == 12
    q3 = client.post("/api/eve/chat", json={"message": "지루성 피부염이나 임산부가 써도 안전해?"}).json()
    assert q3["answer_class"] == "caution"
    assert "전문의·약사 또는 브랜드 고객센터" in q3["answer"]


def test_unknown_question_and_empty_message(monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "mock")
    r = client.post("/api/eve/chat", json={"message": "안녕"}).json()
    assert r["answer_class"] == "cannot_confirm"
    assert client.post("/api/eve/chat", json={"message": ""}).status_code == 422


def test_off_mode_returns_503(monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "off")
    assert client.post("/api/eve/chat", json={"message": "나이아신"}).status_code == 503


@requires_real_db
def test_template_mode_q1_reads_db(monkeypatch):
    """template 모드: Q1을 mock이 아니라 search_my_vanity로 DB에서 계산 (시연 8개 기준, §3.2)."""
    monkeypatch.setenv("CHATBOT_MODE", "template")
    from backend.features.chatbot.tools import search_my_vanity as smv
    monkeypatch.setattr(smv, "vanity_product_ids", lambda db, uid: (list(smv.DEMO_VANITY_PRODUCT_IDS), "user"))
    body = client.post("/api/eve/chat", json={"message": "내 화장대에 나이아신아마이드 든 거 찾아줘"}).json()
    assert body["mode"] == "template"
    assert body["facts"]["vanity_count"] == 8 and body["facts"]["matched_products"] == 6
    assert [r["order"] for r in body["facts"]["results"]] == [3, 3, 4, 6, 8, 9]
    assert sorted(body["facts"]["not_matched"]) == [391, 945]
    none = client.post("/api/eve/chat", json={"message": "내 화장대에 레티놀 든 거"}).json()
    assert none["facts"]["matched_products"] == 0 and "레티놀은 확인되지 않았어요" in none["answer"]


@requires_real_db
def test_template_mode_empty_vanity_guides(monkeypatch):
    """화장대가 비면 시연 8개로 대신하지 않고 '화장대에 담긴 제품이 없어요'로 안내 (§4.3.1 v1.4)."""
    monkeypatch.setenv("CHATBOT_MODE", "template")
    body = client.post("/api/eve/chat", json={"message": "내 화장대에 나이아신아마이드 든 거 찾아줘"}).json()
    assert body["mode"] == "template" and body["facts"]["vanity_count"] == 0
    assert "화장대에 담긴 제품이 없어요" in body["answer"]


def _demo_vanity(monkeypatch):
    from backend.features.chatbot.tools import search_my_vanity as smv
    monkeypatch.setattr(smv, "vanity_product_ids", lambda db, uid: (list(smv.DEMO_VANITY_PRODUCT_IDS), "user"))


@requires_real_db
def test_template_compare_asks_back_then_answers(monkeypatch):
    """Q2 (§3.3, v1.4): 비교 상대는 항상 되묻고, 고르면 사이트 비교와 같은 숫자로 답한다."""
    monkeypatch.setenv("CHATBOT_MODE", "template")
    _demo_vanity(monkeypatch)
    q = {"message": "이 앰플이랑 내 화장대 앰플 뭐가 겹쳐?", "product_id": 1095}
    ask = client.post("/api/eve/chat", json=q).json()
    assert ask["answer_class"] == "ask_back"
    picks = [a["product_id"] for a in ask["actions"]]
    assert 1095 not in picks and 1775 in picks and len(picks) == 7
    body = client.post("/api/eve/chat", json={**q, "compare_product_id": 1775}).json()
    f = body["facts"]
    assert f["shared_count"] == 12 and f["function_tag_overlap"] == ["미백"] and f["overlap_rate"] == 0.22
    assert f["variant"] == "A" and "같은 성분이 12개" in body["answer"] and "%" not in body["answer"]
    assert "향료" in body["answer"] and "4개" in body["answer"]
    assert body["actions"] == []  # 사용자 없음 → 비교 기록 없음 → 이동 버튼 없음 (v1.8)


@requires_real_db
def test_template_compare_variant_b_and_errors(monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "template")
    monkeypatch.setenv("COMPARE_VARIANT", "B")
    body = client.post("/api/eve/chat", json={"message": "비교해 줘", "product_id": 1095, "compare_product_id": 1775}).json()
    assert body["facts"]["variant"] == "B" and "22%" in body["answer"]
    # 12-21: 제품 화면 밖 비교도 가능. 화장대가 비었으면 담으라고 안내하고, 있으면 기준 제품부터 골라요.
    no_screen = client.post("/api/eve/chat", json={"message": "뭐가 겹쳐?"}).json()
    assert "화장대" in no_screen["answer"] and "제품 화면" not in no_screen["answer"]
    base = client.post("/api/eve/chat", json={"message": "뭐가 겹쳐?", "vanity_product_ids": [1095, 1775]}).json()
    if base["actions"] and base["actions"][0]["type"] == "pick_compare_base":
        partner = client.post("/api/eve/chat", json={"message": "뭐가 겹쳐?", "base_product_id": 1095,
                                                    "vanity_product_ids": [1095, 1775]}).json()
        assert [a["product_id"] for a in partner["actions"]] == [1775]
    missing = client.post("/api/eve/chat", json={"message": "비교", "product_id": 1095, "compare_product_id": 99999999}).json()
    assert missing["facts"]["error_code"] == "PRODUCT_NOT_FOUND"


@requires_real_db
def test_template_q3_sensitive_reads_db(monkeypatch):
    """Q3 (§3.4): 화면 제품 1095 → 향료·알레르기 4개·레티놀/살리실 확인 안 됨 + must_say, 단정 표현 없음."""
    monkeypatch.setenv("CHATBOT_MODE", "template")
    body = client.post("/api/eve/chat", json={"message": "지루성 피부염이나 임산부가 써도 안전해?", "product_id": 1095}).json()
    assert body["answer_class"] == "caution" and body["mode"] == "template"
    f = body["facts"]
    assert f["fragrance"] == {"status": "listed", "orders": [11]}
    assert [a["order"] for a in f["allergens"]] == [59, 60, 61, 62]
    assert "4개 표기 (시트랄, 리모넨, 헥실신남알, 리날룰)" in body["answer"]
    assert "레티놀 계열·살리실릭애씨드: 확인되지 않았어요" in body["answer"]
    assert body["must_say"] and body["must_say"][0] in body["answer"]
    for banned in ("안전해요", "위험", "치료", "무향", "알레르기 성분 없음", "사용 가능"):
        assert banned not in body["answer"]
    assert body["actions"][0]["url"] == "/products/1095"


@requires_real_db
def test_template_product_name_ask_back_and_q4(monkeypatch):
    """질문 속 제품명: 여러 개면 되묻기(용량 표시), 고르면 답, DB에 없으면 Q4 (§3.5)."""
    monkeypatch.setenv("CHATBOT_MODE", "template")
    ask = client.post("/api/eve/chat", json={"message": "달바 비타 캡슐 세럼 오일 있어?"}).json()
    assert ask["answer_class"] == "ask_back"
    labels = {a["product_id"]: a["label"] for a in ask["actions"]}
    assert labels[1095].endswith("100ml") and labels[1624].endswith("50ml")
    picked = client.post("/api/eve/chat", json={"message": "달바 비타 캡슐 세럼 오일 있어?", "target_product_id": 1095}).json()
    assert picked["answer_class"] == "factual" and "오일 성분이 13개 있어요" in picked["answer"] and "실리콘은 0개" in picked["answer"]
    q4 = client.post("/api/eve/chat", json={"message": "바다포도 앰플 향료 있어?"}).json()
    assert q4["answer_class"] == "cannot_confirm" and q4["facts"] == {"found": False}
    assert "확인하지 못했어요" in q4["answer"] and [a["key"] for a in q4["actions"]] == ["search"]  # 12-21: 검색·등록 요청으로 이동


@requires_real_db
def test_template_same_product_dedupe_and_vanity_first(monkeypatch):
    """v1.7: 전성분 같은 후보는 하나로, 화장대 제품이 하나면 그걸로, 화면 제품 답에는 '보고 있는'."""
    monkeypatch.setenv("CHATBOT_MODE", "template")
    toner = client.post("/api/eve/chat", json={"message": "라운드랩 독도 토너 기능성 뭐야?"}).json()
    assert toner["answer_class"] == "factual" and toner["facts"]["product_source"] == "name"
    _demo_vanity(monkeypatch)
    dalba = client.post("/api/eve/chat", json={"message": "달바 비타 캡슐 세럼 오일 있어?"}).json()
    assert dalba["facts"]["product"]["product_id"] == 1095
    screen = client.post("/api/eve/chat", json={"message": "향료 있어?", "product_id": 1095}).json()
    assert screen["facts"]["product_source"] == "screen" and "보고 있는 달바" in screen["answer"]


def test_navigate_to_whitelist_only():
    """§4.3.4 v1.8: 화이트리스트 6개만, 번호는 양의 정수만, 번호 없으면 버튼 없음."""
    from backend.features.chatbot.tools import navigate_to as nav
    assert nav.run("my_vanity")["url"] == "/vanity"
    assert nav.run("search")["url"] == "/search?purpose=vanity"
    assert nav.run("compare", {"comparison_id": 7})["url"] == "/compare/7"
    assert nav.run("product_detail", {"product_id": 1095})["url"] == "/products/1095"
    assert nav.run("ingredient_dictionary", {"ingredient_id": 12})["url"] == "/ingredients/12"
    assert nav.run("https://evil.example")["error_code"] == "UNKNOWN_NAV_KEY"
    for bad in (None, "1095", "1/../x", -1, 0, True):
        assert nav.run("product_detail", {"product_id": bad})["error_code"] == "MISSING_PARAM"
    assert nav.action("compare", {"comparison_id": None}) == []


def test_compare_answer_uses_saved_record_button():
    from backend.features.chatbot import service as s
    result = {"products": [{"name": "A", "fragrance_listed": False, "allergens": []},
                           {"name": "B", "fragrance_listed": False, "allergens": []}],
              "shared_count": 3, "function_tag_overlap": [], "a_only_tags": [], "b_only_tags": [],
              "overlap_rate": 0.1, "comparison_id": 7}
    assert s.compare_item(result, "A")["actions"][0]["url"] == "/compare/7"


@requires_real_db
def test_template_navigation_questions(monkeypatch):
    """§8.6 위치 질문: 장소에 맞는 이동 버튼 1개. 성분사전은 번호가 없으니 버튼 없이 안내."""
    monkeypatch.setenv("CHATBOT_MODE", "template")
    r = client.post("/api/eve/chat", json={"message": "루틴 분석 어디서 봐?"}).json()
    assert r["intent"] == "navigation" and [a["url"] for a in r["actions"]] == ["/analysis"]
    v = client.post("/api/eve/chat", json={"message": "내 화장대 화면 어디 있어?"}).json()
    assert [a["url"] for a in v["actions"]] == ["/vanity"]
    i = client.post("/api/eve/chat", json={"message": "성분사전은 어디서 봐?"}).json()
    assert i["intent"] == "navigation" and i["actions"] == []


@requires_real_db
def test_ingredient_clarification_then_explicit_search(monkeypatch):
    """짧은 이름은 목적을 되묻고, 완전한 재질문은 실제 화장대 조회로 이어져요."""
    from backend.features.chatbot.llm import gemini_client, usage
    _demo_vanity(monkeypatch)
    monkeypatch.setenv("CHATBOT_MODE", "live")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(usage, "allow_question", lambda *a: True)
    monkeypatch.setattr(usage, "count_call", lambda *a: True)
    routed = []

    def route(message, **kw):
        routed.append(message)
        return {"tool": "search_my_vanity", "args": {"ingredient": "나이아신마이드"}}, gemini_client.GeminiReply("{}", "fake-model")

    monkeypatch.setattr(gemini_client, "route", route)
    monkeypatch.setattr(gemini_client, "render", lambda *a, **kw: gemini_client.GeminiReply("화장대 8개 중 6개에 나이아신아마이드가 있어요.", "fake-model"))
    ask = client.post("/api/eve/chat", json={"message": "나이아신마이드 있는 제품 찾아줘"}).json()
    assert ask["answer_class"] == "ask_back" and "matched_products" not in ask["facts"]
    cid = ask["conversation_id"]
    bare = client.post("/api/eve/chat", json={"message": "나이아신아마이드", "conversation_id": cid}).json()
    assert bare["answer_class"] == "ask_back" and "matched_products" not in bare["facts"]
    assert "내 화장대에 나이아신아마이드 든 제품 찾아줘" in bare["answer"] and len(routed) == 1
    found = client.post("/api/eve/chat", json={"message": "내 화장대에 나이아신아마이드 든 제품 찾아줘", "conversation_id": cid}).json()
    assert found["conversation_id"] == cid and found["answer_class"] == "factual"
    assert found["facts"]["matched_products"] == 6 and found["facts"]["vanity_count"] == 8
    assert len(routed) == 1


@requires_real_db
def test_order_and_purpose_clarification_then_named_question(monkeypatch):
    monkeypatch.setenv("CHATBOT_MODE", "template")
    for initial, followup in [
        ("몇 번째 성분이에요?", "나이아신아마이드 몇 번째 성분이에요?"),
        ("이 성분 역할이 뭐예요?", "나이아신아마이드 역할이 뭐예요?"),
    ]:
        first = client.post("/api/eve/chat", json={"message": initial, "product_id": 1095}).json()
        assert first["answer_class"] == "ask_back"
        second = client.post("/api/eve/chat", json={"message": followup, "product_id": 1095, "conversation_id": first["conversation_id"]}).json()
        assert second["answer_class"] == "factual"
        if "몇 번째" in followup:
            assert second["facts"]["orders"] == [4] and "4번째" in second["answer"]
        else:
            assert second["intent"] == "ingredient_purpose"
            assert "미백 기능성 성분" in second["answer"]
            assert second["actions"][0]["key"] == "ingredient_dictionary"


@requires_real_db
def test_identity_and_ingredient_purpose_responses(monkeypatch):
    """모델·정체성 질문(Gemini/AI/챗봇)과 성분 정의 질문(살리실릭애씨드가 뭐야) 응답 검증."""
    monkeypatch.setenv("CHATBOT_MODE", "template")

    # 1. 정체성 / 모델 질문
    r_id = client.post("/api/eve/chat", json={"message": "안녕 이브 너 GEMINI API연결되어있어?"}).json()
    assert r_id["intent"] == "capabilities"
    assert "Gemini 기반으로 화장대 제품 성분 분석과 비교를 도와드리고 있어요" in r_id["answer"]
    assert len(r_id["actions"]) == 3

    r_ai = client.post("/api/eve/chat", json={"message": "너 AI야?"}).json()
    assert r_ai["intent"] == "capabilities"
    assert "Gemini 기반" in r_ai["answer"]

    # 2. 성분 정의 질문 (살리실릭애씨드)
    r_sal = client.post("/api/eve/chat", json={"message": "살리실릭애씨드가 뭐야"}).json()
    assert r_sal["intent"] == "ingredient_purpose"
    assert r_sal["answer_class"] == "factual"
    assert "여드름성 피부 완화 기능성 성분" in r_sal["answer"]
    assert "각질·피지 관리" in r_sal["answer"]
    assert "106개 제품" in r_sal["answer"]
    assert r_sal["actions"][0]["url"] == "/ingredients/87"


@requires_real_db
def test_failed_live_router_does_not_return_demo_vanity(monkeypatch):
    from backend.features.chatbot.llm import gemini_client, usage
    monkeypatch.setenv("CHATBOT_MODE", "live")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(usage, "allow_question", lambda *a: True)
    monkeypatch.setattr(usage, "count_call", lambda *a: True)

    def timeout(*a, **kw):
        raise gemini_client.GeminiError("timeout")

    monkeypatch.setattr(gemini_client, "route", timeout)
    # 기존 mock 선택기는 '나이아신' 글자만 있으면 고정 데모 6/8을 반환했어요.
    body = client.post("/api/eve/chat", json={"message":"나이아신마이드 있는 제품 찾아줘"}).json()
    assert body["mode"] == "template" and body["answer_class"] == "cannot_confirm"
    assert body["facts"] == {} and "6개" not in body["answer"]


@requires_real_db
def test_product_pick_with_original_question_keeps_functional_notices(monkeypatch):
    """제품 선택 후 원래 질문·선택 번호를 함께 보내면 필수 기능성 안내를 유지해요."""
    monkeypatch.setenv("CHATBOT_MODE", "template")
    message = "달바 비타 캡슐 세럼 기능성 있나요?"
    ask = client.post("/api/eve/chat", json={"message":message}).json()
    assert ask["answer_class"] == "ask_back"
    assert 1095 in [a["product_id"] for a in ask["actions"]]
    picked = client.post("/api/eve/chat", json={"message":message,"target_product_id":1095,
                        "conversation_id":ask["conversation_id"]}).json()
    assert picked["answer_class"] == "factual"
    assert "기능성 확인 상태" in picked["answer"] and "기능성 확인 기준일" in picked["answer"]
    assert all(required in picked["answer"] for required in picked["must_say"])

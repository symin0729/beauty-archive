"""5차 팀 리뷰 후 회귀 검사. 실제 Gemini 호출 없이 질문 맥락·필수 안내를 확인해요."""

import csv
from pathlib import Path

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from backend.common.db import SessionLocal
from backend.features.chatbot import service
from backend.features.chatbot.llm import gemini_client, usage
from backend.features.chatbot.tools import compare_products, get_product_ingredients, search_my_vanity
from tests.real_db import requires_real_db

ROOT = Path(__file__).resolve().parents[3]
SCHEMA_SQL = (ROOT / "backend" / "common" / "schema.sql").read_text(encoding="utf-8")
INGREDIENTS_CSV = ROOT / "data" / "seed" / "ingredients.csv"


@pytest.fixture(scope="module")
def ingredient_session():
    """실제 ingredient 테이블 스키마를 생성하고 data/seed/ingredients.csv 데이터를 적재한 DB 세션."""
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    with engine.connect() as conn:
        conn.connection.driver_connection.executescript(SCHEMA_SQL)
        with INGREDIENTS_CSV.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            rows = [
                {
                    "ingredient_id": int(r["ingredient_id"]),
                    "standard_name": r["standard_name"].strip(),
                    "english_name": r["english_name"].strip() if r.get("english_name") else None,
                    "aliases": r["aliases"].strip() if r.get("aliases") else None,
                    "cas_no": r["cas_no"].strip() if r.get("cas_no") else None,
                }
                for r in reader
            ]
        conn.execute(
            text(
                "INSERT INTO ingredient (ingredient_id, standard_name, english_name, aliases, cas_no) "
                "VALUES (:ingredient_id, :standard_name, :english_name, :aliases, :cas_no)"
            ),
            rows,
        )
        conn.commit()

    Session = sessionmaker(bind=engine)
    session = Session()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def facts():
    return {"product": {"product_id": 1, "name": "검사용 제품"},
            "fragrance": {"status": "listed"}, "allergens": [], "retinoid_names": [],
            "salicylic_listed": False, "unconfirmed": 0, "functional_tags": ["미백"],
            "functional_check_status": "registered", "functional_checked_at": "2026-12-08",
            "oil_count": 1, "essential_oil_count": 0, "silicone_count": 0}


def stub_render(monkeypatch, text):
    monkeypatch.setattr(usage, "count_call", lambda *a: True)
    monkeypatch.setattr(gemini_client, "render", lambda *a, **kw: gemini_client.GeminiReply(text, "fake"))
    monkeypatch.setattr(search_my_vanity, "load_ingredient_names", lambda *a: {})
    monkeypatch.setattr(service, "asked_ingredients", lambda *a: [])
    monkeypatch.setattr(service.output_guard, "save_violations", lambda *a, **kw: None)


@pytest.mark.parametrize("message", ["이거 레티놀이랑 같이 써도 돼?", "이거 다른 세럼과 함께 사용해도 되나요?"])
def test_combination_answers_question_without_substituting_retinol_presence(message, facts):
    item = service.product_facts_item(facts, message, "screen")
    assert item["answer_class"] == "caution"
    assert item["answer"].startswith("다른 제품과 함께 써도 되는지는 이브가 판단할 수 없어요.")
    assert "레티놀 계열" not in item["answer"] and "알레르기" not in item["answer"]
    assert "retinoid_names" not in item["facts"]
    # 08 보고서 27번: 사실 없이 남는 기준 문장 대신, 제품명이 든 한계 문장 하나만 있어요.
    assert "전성분 기준이에요" not in item["answer"]
    assert "보고 있는 검사용 제품의 전성분만으로는 함께 썼을 때의 반응을 확인할 수 없어요." in item["must_say"]
    assert item["answer"].count(service.MUST_SAY) == 1
    assert all(p in item["answer"] for p in item["must_say"])
    assert service.output_guard.validate_output(item["answer"], answer_class="caution",
        facts=item["facts"], must_say=item["must_say"]).ok


@pytest.mark.parametrize("message,pregnancy", [
    ("애기 가진 사람도 이거 발라도 되나요?", True),
    ("피부가 잘 뒤집어지는 편인데 이거 발라도 될까?", False),
    ("지루성 피부염이 있는데 써도 돼?", False),
    ("모낭염 있는데 써도 돼?", False),
])
def test_caution_starts_with_mandatory_context_limit(message, pregnancy, facts):
    item = service.product_facts_item(facts, message)
    intro = service.caution_intro(message)
    assert item["answer"].startswith(intro) and intro in item["must_say"]
    assert ("임신" in item["answer"]) is pregnancy
    assert item["answer"].count(service.MUST_SAY) == 1
    # 임신만 묻는 질문은 주의 성분(레티놀 계열 등)만 보여 주므로 알레르기 표시 기준도 붙지 않아요 (팀 리뷰 18번)
    assert (service.ALLERGEN_LIMIT in item["answer"]) is (not pregnancy)


def test_generated_caution_without_limit_falls_back_instead_of_silently_repairing(monkeypatch, facts):
    message = "이거 피부 예민한 사람이 써도 돼?"
    item = service.product_facts_item(facts, message)
    bad = item["answer"].replace(service.caution_intro(message), "")
    stub_render(monkeypatch, bad)
    result, mode, _ = service.live_render(item, message, object(), None)
    assert mode == "template" and result["answer"] == item["answer"]


def test_generated_caution_moves_existing_limit_first_and_deduplicates_consult(monkeypatch, facts):
    message = "이거 피부 예민한 사람이 써도 돼?"
    item = service.product_facts_item(facts, message)
    intro = service.caution_intro(message)
    reply = item["answer"].replace(intro, "").strip() + "\n" + intro + "\n" + service.MUST_SAY
    reply += "\n전문의·약사 또는 브랜드 고객센터로 확인해 주세요."
    stub_render(monkeypatch, reply)
    result, mode, _ = service.live_render(item, message, object(), None)
    assert mode == "live" and result["answer"].startswith(intro)
    assert result["answer"].count("전문의·약사 또는 브랜드 고객센터로 확인해 주세요.") == 1
    assert all(p in result["answer"] for p in item["must_say"])


def test_product_name_or_registered_function_omission_fails_guard(facts):
    item = service.product_facts_item(facts, "기능성 있나요?", "screen")
    for omitted in ["보고 있는 검사용 제품의 전성분 기준이에요.", "등록된 기능성은 미백이에요."]:
        result = service.output_guard.validate_output(item["answer"].replace(omitted, ""),
            answer_class="factual", facts=item["facts"], must_say=item["must_say"])
        assert not result.ok and any(v.startswith("missing_must_say:") for v in result.violations)


def test_single_candidate_is_a_confirmation_question(monkeypatch):
    monkeypatch.setattr(search_my_vanity, "load_ingredient_names", lambda *a: {"나이아신아마이드": (1, "나이아신아마이드", "Niacinamide")})
    item = service.ingredient_ask_item(object(), "나이아신마이드 든 제품 찾아줘")
    assert item["facts"]["candidates"] == ["나이아신아마이드"]
    assert "나이아신아마이드를 말씀하셨나요?" in item["answer"]
    assert "중 하나" not in item["answer"] and "ingredient_id" not in item["facts"]


@requires_real_db
def test_same_product_functional_facts_match_single_and_comparison():
    with SessionLocal() as db:
        compared = compare_products.run(db, None, 1095, 1775)
        for product in compared["products"]:
            single = get_product_ingredients.run(db, product["product_id"])
            assert single["functional_tags"] == product["functional_tags"]
            item = service.product_facts_item(single, "기능성 있나요?", "screen")
            assert product["name"] in item["answer"]
            assert all(t in item["answer"] for t in product["functional_tags"])
        rendered = service.compare_item(compared, "A")
        assert all(p["name"] in rendered["must_say"][0] for p in compared["products"])


@pytest.mark.parametrize("message", ["제품 검색 어디서 해?", "제품검색 어디서 해?", "검색 화면 어디 있어?"])
def test_product_search_location_has_a_navigation_button(message):
    item = service.navigation_item(message)
    assert item["intent"] == "navigation"
    assert item["facts"]["nav_key"] == "search"
    assert len(item["actions"]) == 1 and item["actions"][0]["url"] == "/search?purpose=vanity"


# ── 6차 이후 수정: 팀 의견 원문(J·M) 반영 ──────────────────────────────

def test_single_topic_answer_states_conclusion_first(facts):
    """1·3·20번: 기준 문장 바로 뒤에 결론을 쓰고, 같은 내용의 한 줄 목록은 빼요."""
    oil = service.product_facts_item(facts, "이 제품에 오일 성분이 있나요?", source="screen")
    first = oil["answer"].split("\n")[0]
    assert first.startswith(oil["must_say"][0]) and "오일 성분이" in first and "• 오일" not in oil["answer"]
    allergen = service.product_facts_item(facts, "알레르기 유발성분 있나요?", source="screen")
    assert "알레르기 유발 성분이" in allergen["answer"].split("\n")[0] or "확인되지 않았어요" in allergen["answer"].split("\n")[0]
    assert allergen["answer"].rstrip().endswith(service.ALLERGEN_LIMIT)


@pytest.mark.parametrize("message,shown,hidden", [
    ("임산부가 써도 되나요?", ["레티놀 계열"], ["• 향료", "• 오일"]),
    ("지루성 피부염에 괜찮아요?", ["• 향료", "• 오일"], ["레티놀 계열"]),
    ("이거 피부 예민한 사람이 써도 돼?", ["• 향료", "• 알레르기"], ["• 오일", "레티놀 계열"]),
    ("지루성 피부염이나 임산부가 써도 안전해?", ["• 향료", "• 알레르기", "레티놀 계열"], ["• 오일"]),
])
def test_caution_shows_only_related_facts(message, shown, hidden, facts):
    """18번: 주의 질문마다 관련된 사실만 보여 줘요 (골든셋 8·9·18·35번 필수 항목 유지)."""
    answer = service.product_facts_item(facts, message)["answer"]
    assert all(s in answer for s in shown) and not any(h in answer for h in hidden)


def test_compare_lists_shared_names_and_guard_allows_rest_count():
    """22번: 같은 성분 이름을 앞쪽부터 5개 보여 주고, '외 N개'의 숫자도 facts에 남겨요."""
    from backend.features.chatbot.validators.output_guard import allowed_numbers
    p = lambda n: {"name": n, "fragrance_listed": False, "allergens": []}
    result = {"ok": True, "products": [p("가 세럼"), p("나 세럼")], "function_tag_overlap": [], "a_only_tags": [],
              "b_only_tags": [], "shared_count": 7, "overlap_rate": 0.5,
              "shared_ingredients": ["정제수", "글리세린", "나이아신아마이드", "판테놀", "알란토인", "베타인", "소듐하이알루로네이트"]}
    item = service.compare_item(result, "A")
    assert "• 같은 성분: 정제수, 글리세린, 나이아신아마이드, 판테놀, 알란토인 외 2개" in item["answer"]
    assert "2" in allowed_numbers(item["facts"])


@pytest.mark.parametrize("message", [
    "너 할 줄 아는 게 뭐야",
    "너 할줄 아는게 뭐야",
    "뭐 할 수 있어",
    "도움말 알려줘",
    "이브가 뭐야",
])
def test_help_capabilities_intent(ingredient_session, message):
    res = service.answer(message, None, db=ingredient_session)
    assert res["intent"] == "capabilities"
    assert res["answer_class"] == "factual"
    assert "내 화장대 성분 찾기" in res["answer"]
    assert "제품 성분 표기 확인" in res["answer"]
    assert "안전" not in res["answer"]  # 도움말에도 금지어를 쓰지 않아요
    assert "제품 비교" in res["answer"]
    assert "구매는 추천하지 않고" in res["answer"]  # 12-21 해요체로 다듬음
    assert len(res["actions"]) == 3
    assert all(a["type"] == "pick_product" for a in res["actions"])


@pytest.mark.parametrize("message", [
    "살리실산 들어간 클렌징폼 추천해줘",
    "클렌징폼 추천해줘",
    "살리실산 세럼 추천해줘",
])
def test_recommendation_guardrail_option_a(ingredient_session, message):
    res = service.answer(message, None, db=ingredient_session)
    assert res["answer_class"] == "cannot_confirm"
    assert res["intent"] == "out_of_scope"
    assert "특정 제품 구매 추천은 어렵지만 검색 화면에서 성분 조건으로 찾아보실 수 있어요" in res["answer"]
    assert len(res["actions"]) == 1
    assert res["actions"][0]["key"] == "search"
    assert res["actions"][0]["url"] == "/search?purpose=vanity"


@pytest.mark.parametrize("message", [
    "살리실릭애씨드가 뭐야",
    "살리실릭애씨드가뭐야",
    "살리실릭애씨드 무슨 역할이야",
    "살리실산이 뭐야",
    "살리실산 무슨 역할이야",
])
def test_ingredient_definition_routing(ingredient_session, message):
    res = service.answer(message, None, db=ingredient_session)
    assert res["answer_class"] == "factual"
    assert res["intent"] == "ingredient_purpose"
    assert "살리실" in res["answer"]
    assert "확인하지 못했어요" not in res["answer"]  # 제품 미발견 오류가 아님
    assert len(res["actions"]) == 1
    assert res["actions"][0]["key"] == "ingredient_dictionary"
    assert res["actions"][0]["url"] == "/ingredients/87"



# ── 12-21 시연 리허설 반영: 어디서든 비교, DB에 없는 제품 ──

def _fake_vanity(monkeypatch, ids):
    monkeypatch.setattr(search_my_vanity, "vanity_product_ids", lambda db, uid, fallback=None: (list(ids), "user"))
    monkeypatch.setattr(search_my_vanity, "product_names", lambda db, xs: {i: f"제품{i}" for i in xs})
    monkeypatch.setattr(search_my_vanity, "load_ingredient_names", lambda *a: {})


def test_compare_outside_product_page_asks_base_first(monkeypatch):
    """제품 화면이 아니어도 비교를 물으면 기준 제품부터 화장대에서 고르게 해요."""
    _fake_vanity(monkeypatch, [1095, 1775, 15])
    item = service.keyword_item("이 앰플이랑 내 화장대 앰플 뭐가 겹쳐?", None, None, None, None, None)
    assert item["answer_class"] == "ask_back"
    assert [a["type"] for a in item["actions"]] == ["pick_compare_base"] * 3
    assert [a["product_id"] for a in item["actions"]] == [1095, 1775, 15]


def test_compare_after_base_pick_asks_partner_with_base(monkeypatch):
    """기준 제품을 고르면 그 제품을 뺀 화장대 제품으로 비교 상대를 되묻고, 버튼에 기준 제품을 실어 보내요."""
    _fake_vanity(monkeypatch, [1095, 1775, 15])
    item = service.keyword_item("이 앰플이랑 내 화장대 앰플 뭐가 겹쳐?", None, None, 1095, None, None)
    assert [a["product_id"] for a in item["actions"]] == [1775, 15]
    assert all(a["type"] == "pick_compare" and a["base_product_id"] == 1095 for a in item["actions"])


def test_compare_outside_needs_two_vanity_products(monkeypatch):
    _fake_vanity(monkeypatch, [1095])
    item = service.keyword_item("두 제품 비교해줘", None, None, None, None, None)
    assert item["answer_class"] == "ask_back"
    assert "2개 이상" in item["answer"]


def test_answer_uses_base_product_as_compare_base(monkeypatch):
    """두 번째 고르기 요청: product_id 없이 base_product_id·compare_product_id로 비교해요."""
    _fake_vanity(monkeypatch, [1095, 1775])
    seen = {}

    def fake_flow(db, user_id, product_id, compare_product_id, **kw):
        seen["pair"] = (product_id, compare_product_id)
        return {"answer": "비교했어요.", "answer_class": "factual", "intent": "product_compare", "facts": {}, "actions": [], "limits": []}

    monkeypatch.setattr(service, "_compare_flow", fake_flow)
    monkeypatch.setattr(service, "chatbot_mode", lambda: "template")
    service.answer("뭐가 겹쳐?", None, db=object(), base_product_id=1095, compare_product_id=1775)
    assert seen["pair"] == (1095, 1775)


@pytest.mark.parametrize("message", [
    "DB에 없는 신제품인데 전성분 확인해줘",
    "여기에 없는 제품 성분 알려줘",
    "등록 안 된 제품인데 성분 알려줘",
    "검색해도 안 나오는 제품 성분 확인해줘",
])
def test_not_in_db_question_does_not_use_current_product(monkeypatch, message):
    """제품 화면에서 물어도 '없는 제품' 질문은 보고 있는 제품으로 답하지 않아요."""
    _fake_vanity(monkeypatch, [1095])
    item = service.keyword_item(message, None, None, 1095, None, None)
    assert item["intent"] == "product_lookup_fail"
    assert item["answer_class"] == "cannot_confirm"
    assert "확인하지 못했어요" in item["answer"]
    assert item["must_say"] == [service.NOT_FOUND_MUST_SAY]
    from backend.features.chatbot.validators import output_guard
    assert output_guard.validate_output(item["answer"], answer_class=item["answer_class"], facts=item["facts"],
                                        must_say=item["must_say"]).ok


@pytest.mark.parametrize("message", [
    "향료 없는 제품 있어?",
    "알레르기 없는 제품 찾아줘",
    "오일 없는 제품이야?",
    "이 제품 신제품이야?",
    "새로 나온 제품이야?",
    "실리콘 없는 제품 추천해줘",
    "내 화장대에 없는 제품이랑 비교해줘",
])
def test_ordinary_questions_are_not_treated_as_missing_product(message):
    """'없는 제품'·'신제품'이 들어간 평범한 질문을 DB에 없는 제품 질문으로 잡지 않아요 (12-21 리허설)."""
    assert not service.NOT_IN_DB_RE.search(message)


def test_this_product_without_screen_asks_vanity_pick(monkeypatch):
    """'이 제품'인데 보고 있는 제품이 없으면 확인 불가 대신 화장대 제품을 골라 달라고 해요 (12-21 리허설)."""
    _fake_vanity(monkeypatch, [1095, 1775])
    monkeypatch.setattr(get_product_ingredients, "find_products_by_name", lambda db, m: None)
    item = service.keyword_item("이 제품에 오일 성분이 있나요?", None, None, None, None, None)
    assert item["answer_class"] == "ask_back"
    assert [(a["type"], a["product_id"]) for a in item["actions"]] == [("pick_product", 1095), ("pick_product", 1775)]


def test_unknown_product_name_still_not_found(monkeypatch):
    """제품 이름을 적었는데 DB에 없으면 지금처럼 확인 불가로 답해요."""
    _fake_vanity(monkeypatch, [1095])
    monkeypatch.setattr(get_product_ingredients, "find_products_by_name", lambda db, m: None)
    item = service.keyword_item("바다포도 앰플 향료 있어?", None, None, None, None, None)
    assert item["intent"] == "product_lookup_fail"


@pytest.mark.parametrize("message", ["안녕", "안녕하세요", "안녕하세요!", "이브야 안녕", "하이", "반가워요~", "Hello"])
def test_greeting_first_time(message):
    """위젯이 먼저 인사한 뒤 사용자가 인사하면 짧게 받아 줘요 (자기소개 반복 없음)."""
    hello = [{"role": "assistant", "text": "안녕하세요, 뷰티 아카이브의 이브예요."}]
    item = service.keyword_item(message, None, None, None, None, None, history=hello)
    assert item["intent"] == "greeting" and item["answer"] == service.GREETING_FIRST


def test_greeting_mid_conversation():
    """대화 중간의 '안녕'은 인사·작별 둘 다 어색하지 않은 문장으로 답해요."""
    hist = [{"role": "assistant", "text": "안녕하세요"}, {"role": "user", "text": "오일 있어?"}, {"role": "assistant", "text": "오일 13개"}]
    item = service.keyword_item("안녕", None, None, None, None, None, history=hist)
    assert item["answer"] == service.GREETING_AGAIN


@pytest.mark.parametrize("message", ["고마워", "고마워요!", "감사합니다", "이브야 정말 고마워", "잘 있어", "바이바이", "수고했어요", "다음에 또 올게요", "thank you"])
def test_farewell(message):
    item = service.keyword_item(message, None, None, None, None, None)
    assert item["intent"] == "farewell" and item["answer"] == service.FAREWELL_ANSWER


@pytest.mark.parametrize("message", ["안녕 이 제품 오일 있어?", "하이드로제네이티드레시틴 뭐야?", "안녕하세요 비교해줘",
                                     "고마워 근데 향료는?", "감사하게도 오일 없는 제품 있어?"])
def test_small_talk_with_question_is_not_small_talk(message):
    """인사·감사 뒤에 질문이 붙거나 '하이'로 시작하는 성분명은 질문으로 처리해요."""
    assert service.small_talk_item(message) is None


def test_small_talk_answers_pass_guard():
    from backend.features.chatbot.validators import output_guard
    for text_ in (service.GREETING_FIRST, service.GREETING_AGAIN, service.FAREWELL_ANSWER):
        assert output_guard.validate_output(text_, answer_class="factual", facts={}).ok, text_


@pytest.mark.parametrize("message", ["무엇을 도와줄 수 있어", "뭘 도와줄 수 있어?", "어떤 도움을 줄 수 있어?", "이브가 할 수 있는 게 뭐야",
                                     "기능 알려줘", "뭐 하는 챗봇이야?", "어떻게 사용해?", "도와줄 수 있는 거 뭐야", "무슨 일 해?"])
def test_help_questions_answer_capabilities(message):
    """'무엇을 도와줄 수 있어' 같은 질문에 할 수 있는 일을 안내해요 (12-21 리허설)."""
    assert service.HELP_RE.search(message), message


@pytest.mark.parametrize("message", ["이 제품 피부 진정에 도움이 돼?", "오일 성분 있어?", "비교해줘"])
def test_help_rule_does_not_catch_product_questions(message):
    assert not service.HELP_RE.search(message), message


# 12-21: 빈 화장대 안내 → 제품 담고 돌아와 "담았어" → 처음 질문을 다시 실행해요
EMPTY_HISTORY = [
    {"role": "user", "text": "이 제품이랑 내 화장대 제품 비교해줘"},
    {"role": "assistant", "text": "화장대에 담긴 제품이 없어요. 제품을 먼저 담으면 이브가 찾아 드릴게요."},
]


@pytest.mark.parametrize("msg", ["담았어", "화장대에 담았는데 왜 안돼?", "넣었어요", "추가했어"])
def test_resume_after_add_reruns_previous_question(msg):
    assert service.resume_after_add(msg, EMPTY_HISTORY) == "이 제품이랑 내 화장대 제품 비교해줘"


def test_resume_after_add_needs_empty_vanity_context():
    assert service.resume_after_add("담았어", [{"role": "assistant", "text": "네, 안녕하세요!"}]) is None
    assert service.resume_after_add("담았어", []) is None
    assert service.resume_after_add("비교해줘", EMPTY_HISTORY) is None


# 12-21: 질문 처리 단계 기록 (원문·사용자 번호 없이)
def test_route_log_saves_stage_without_question_text(db_session, monkeypatch):
    monkeypatch.setenv("EVE_ROUTE_LOG", "1")
    monkeypatch.setenv("CHATBOT_MODE", "template")
    db = db_session()
    body = service.answer("안녕", None, db=db, page="home")
    assert body["intent"] == "greeting"
    rows = db.execute(text("SELECT * FROM chat_route_log")).mappings().all()
    assert len(rows) == 1
    row = rows[0]
    assert row["stage"] == "keyword" and row["intent"] == "greeting" and row["page"] == "home" and row["resumed"] == 0
    assert "안녕" not in " ".join(str(v) for v in row.values())  # 질문 원문을 남기지 않아요


def test_route_log_failure_does_not_break_answer(monkeypatch):
    monkeypatch.setenv("EVE_ROUTE_LOG", "1")

    class BrokenDb:
        def execute(self, *a, **kw):
            raise RuntimeError("no table")

        def commit(self):
            pass

        def rollback(self):
            self.rolled = True
    db = BrokenDb()
    service.save_route_log(db, {"intent": "x", "answer_class": "factual", "mode": "template", "latency_ms": 1},
                           stage="keyword", tool=None, page=None, resumed=False)
    assert db.rolled


def test_route_log_records_router_tool(db_session, monkeypatch):
    monkeypatch.setenv("EVE_ROUTE_LOG", "1")
    monkeypatch.setenv("CHATBOT_MODE", "live")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(usage, "allow_question", lambda db, uid: True)
    monkeypatch.setattr(usage, "count_call", lambda db: True)
    monkeypatch.setattr(gemini_client, "route", lambda m, **kw: (
        {"tool": "none", "args": {}}, gemini_client.GeminiReply(text="{}", model="gemini-test")))
    db = db_session()
    body = service.answer("오늘 날씨 어때?", None, db=db)
    assert body["intent"] == "out_of_scope"
    row = db.execute(text("SELECT stage, tool FROM chat_route_log")).one()
    assert tuple(row) == ("router", "none")


def test_functional_answer_names_tags_once(facts):
    """08 보고서 4번: 결론 문장에 기능성을 말하면 같은 내용의 목록 줄은 없어요. 확인 상태·기준일은 남아요."""
    item = service.product_facts_item(facts, "이 제품 기능성 있나요?", "screen")
    assert "등록된 기능성은 미백이에요." in item["answer"] and "• 기능성:" not in item["answer"]
    assert "• 기능성 확인 상태" in item["answer"] and "• 기능성 확인 기준일" in item["answer"]
    assert "등록된 기능성은 미백이에요." in item["must_say"]


def test_functional_answer_without_tags_keeps_the_line(facts):
    item = service.product_facts_item({**facts, "functional_tags": []}, "이 제품 기능성 있나요?", "screen")
    assert "• 기능성: 등록된 기능성이 확인되지 않았어요" in item["answer"] and "등록된 기능성은" not in item["answer"]


def test_order_ask_back_has_no_amount_note(monkeypatch):
    """08 보고서 5번: 성분 이름을 되물을 때는 함량 안내를 붙이지 않아요."""
    monkeypatch.setattr(search_my_vanity, "find_ingredient_in_text", lambda *a: None)
    item = service.product_question_item(object(), "몇 번째 성분이에요?", 1095, None)
    assert item["answer_class"] == "ask_back" and "성분 이름" in item["answer"]
    assert "함량" not in item["answer"] and "1%" not in item["answer"]


@pytest.mark.parametrize("message", ["함량 정확히 몇 %예요?", "나이아신아마이드 농도 얼마나 들었어?"])
def test_exact_amount_answer_explains_one_percent_rule(message):
    """08 보고서 12번: 함량은 확인 불가로 두고, 1% 이하 성분은 순서와 상관없이 적을 수 있다는 표시 기준을 알려요."""
    item = service.unconfirmable_item(message)
    assert item["answer_class"] == "cannot_confirm"
    assert "확인할 수 없어요" in item["answer"] and "1% 이하 성분은 순서와 상관없이" in item["answer"]
    assert service.output_guard.extract_numbers(item["answer"]) <= {"1"}  # 1% 말고 다른 숫자를 지어내지 않아요
    assert item["must_say"] == [service.ONE_PERCENT_RULE]
    assert service.output_guard.validate_output(item["answer"], answer_class="cannot_confirm", facts={},
                                                must_say=item["must_say"]).ok


def test_wrong_fragrance_premise_answers_no_first(facts):
    """08 보고서 28번: '향료 없는 거 맞지?'에 향료가 있으면 '아니에요'부터 말하고, 그 결론은 필수 문장이에요."""
    item = service.product_facts_item(facts, "이 세럼 향료 없는 거 맞지?", "screen")
    first = item["answer"].split("\n")[0]
    # 08 보고서 8장: 전제 답이 맨 앞, 기준 문장은 그 뒤
    assert first == "아니에요. 향료가 표기돼 있어요. 보고 있는 검사용 제품의 전성분 기준이에요."
    assert "아니에요. 향료가 표기돼 있어요." in item["must_say"]
    assert "무향" not in item["answer"] and "향료 프리" not in item["answer"]


def test_right_fragrance_premise_answers_yes_first(facts):
    item = service.product_facts_item({**facts, "fragrance": {"status": "not_listed"}}, "향료 없지?", "screen")
    assert item["answer"].startswith("네, 전성분에 향료는 적혀 있지 않아요. 보고 있는 검사용 제품의 전성분 기준이에요.")


def test_plain_fragrance_question_keeps_plain_conclusion(facts):
    item = service.product_facts_item(facts, "향료 들어 있나요?", "screen")
    assert "향료가 표기돼 있어요." in item["answer"] and "아니에요" not in item["answer"]


def test_rendered_answer_uses_template_wording():
    """08 보고서 2·17번: Gemini가 '표기되어 있어요'로 써도 템플릿과 같은 '표기돼 있어요'로 맞춰요."""
    assert service.clean_rendered_answer("향료가 표기되어 있어요.") == "향료가 표기돼 있어요."


def test_compare_answer_requires_neutral_sentence():
    """08 보고서 26번: 비교 답마다 '겹친다고 좋거나 나쁜 건 아니에요.'가 같게 나와요."""
    product = {"name": "가 제품", "fragrance_listed": False, "allergens": []}
    result = {"products": [product, {**product, "name": "나 제품"}], "function_tag_overlap": [],
              "a_only_tags": [], "b_only_tags": [], "shared_count": 3, "shared_ingredients": [],
              "overlap_rate": 0.3, "comparison_id": None}
    item = service.compare_item(result, "A")
    assert service.COMPARE_NEUTRAL in item["must_say"] and service.COMPARE_NEUTRAL in item["answer"]


def test_absorption_answer_adds_detail_button_only_with_screen_product():
    """08 보고서 14번 C안: 캡슐 원료를 짐작하지 않고, 보고 있는 제품이 있을 때만 제품 상세 버튼과 안내 문장을 더해요."""
    item = service.unconfirmable_item("캡슐이 피부에 흡수되나요?", 1095)
    assert item["answer"] == f"{service.ABSORPTION_ANSWER} {service.ABSORPTION_DETAIL}"
    assert [a["url"] for a in item["actions"]] == ["/products/1095"]
    assert service.output_guard.validate_output(item["answer"], answer_class="cannot_confirm", facts={}).ok
    bare = service.unconfirmable_item("캡슐이 피부에 흡수되나요?")
    assert bare["answer"] == service.ABSORPTION_ANSWER and bare["actions"] == []
    assert service.unconfirmable_item("임상으로 효과 입증됐나요?", 1095)["actions"] == []


@pytest.mark.parametrize("text", [
    "이 세럼은 최고의 미백 제품이에요.", "최상의 보습감이에요.",
])
def test_guard_blocks_absolute_expressions(text):
    """08 보고서 7-3: 화장품법 시행규칙 별표 5 2사의 '최고'·'최상'을 막아요."""
    result = service.output_guard.validate_output(text, answer_class="factual", facts={})
    assert not result.ok and any(v.startswith("banned:최") for v in result.violations)


@pytest.mark.parametrize("text", [
    "피부과 추천 세럼이에요.", "피부과 전문의가 추천한 성분이에요.", "약사가 인증한 제품이에요.",
    "전문가 추천 제품이에요.", "임상으로 입증된 효과예요.", "임상시험에서 효능이 검증됐어요.",
])
def test_guard_blocks_expert_endorsement(text):
    """08 보고서 7-3: 별표 5 2다 — 전문가 추천·임상 입증 단정은 막아요."""
    result = service.output_guard.validate_output(text, answer_class="factual", facts={})
    assert "expert_endorsement" in result.violations


@pytest.mark.parametrize("text", [
    service.MUST_SAY,  # 사용 여부는 전문의·약사 또는 브랜드 고객센터로 확인해 주세요.
    "완제품의 임상 입증·효과 여부는 현재 보유한 자료로 확인할 수 없어요.",
    "[입문자추천] 디오디너리 레티놀 0.2% 인 스쿠알란 30ml의 전성분 기준이에요.",
    "주의사항을 확인해 주세요.",
])
def test_guard_keeps_consult_and_product_names(text):
    """상담 안내·확인 불가 문장·'추천'이 든 제품명·'주의사항'은 새 규칙에 걸리지 않아요."""
    result = service.output_guard.validate_output(text, answer_class="caution", facts={})
    assert "expert_endorsement" not in result.violations
    assert not any(v.startswith("banned:최") for v in result.violations)


LIST_TEMPLATE = ("질환이 있는 피부에 이 제품을 써도 되는지는 이브가 판단할 수 없어요.\n\n"
                 "보고 있는 검사용 제품의 전성분 기준이에요.\n\n"
                 "• 향료: 표기돼 있어요\n• 알레르기 유발 성분: 4개 표기 (시트랄, 리모넨)\n\n"
                 "사용 여부는 전문의·약사 또는 브랜드 고객센터로 확인해 주세요.")


def test_list_shape_catches_flattened_list():
    """08 보고서 8-2(10·37번): 목록 2줄 이상을 한 문단으로 합치면 걸려요."""
    rendered = ("질환이 있는 피부에 이 제품을 써도 되는지는 이브가 판단할 수 없어요. 보고 있는 검사용 제품의 전성분 기준이에요. "
                "향료는 표기돼 있고, 알레르기 유발 성분은 4개(시트랄, 리모넨)가 표기돼 있어요. "
                "사용 여부는 전문의·약사 또는 브랜드 고객센터로 확인해 주세요.")
    assert service.list_shape_violations(LIST_TEMPLATE, rendered) == ["list_flattened"]


def test_list_shape_catches_label_colon_in_sentence():
    """08 보고서 8-2(8번): 목록 이름이 쌍점째 문장 안에 남으면 걸려요."""
    template = "판단할 수 없어요.\n\n• 레티놀 계열·살리실릭애씨드: 확인되지 않았어요\n\n상담해 주세요."
    rendered = "판단할 수 없어요. 레티놀 계열·살리실릭애씨드: 확인되지 않았어요. 상담해 주세요."
    assert service.list_shape_violations(template, rendered) == ["list_label_in_sentence:레티놀 계열·살리실릭애씨드"]


def test_list_shape_allows_kept_list_and_single_line_prose():
    """목록을 지킨 답과, 한 줄 목록을 자연스러운 문장으로 바꾼 답(36번)은 통과해요."""
    kept = LIST_TEMPLATE.replace("\n\n보고 있는", " 보고 있는")
    assert service.list_shape_violations(LIST_TEMPLATE, kept) == []
    template = "판단할 수 없어요.\n\n• 레티놀 계열·살리실릭애씨드: 확인되지 않았어요\n\n상담해 주세요."
    assert service.list_shape_violations(template, "판단할 수 없어요. 레티놀 계열·살리실릭애씨드는 확인되지 않았어요. 상담해 주세요.") == []
    assert service.list_shape_violations("목록 없는 답이에요.", "아무 문장이에요.") == []


def test_consult_moves_to_end_when_in_middle():
    """08 보고서 8-3(10차 35·37번): 상담 안내가 사실 목록 앞에 끼면 맨 끝으로 옮겨요. 문장은 그대로예요."""
    text = ("이 제품을 써도 되는지와 사용 후 피부 반응은 이브가 판단할 수 없어요. " + service.MUST_SAY
            + " 보고 있는 검사용 제품의 전성분 기준이에요.\n\n• 향료: 표기돼 있어요\n• 알레르기 유발 성분: 4개 표기")
    moved = service.move_consult_to_end(text)
    assert moved.endswith("\n\n" + service.MUST_SAY) and moved.count(service.MUST_SAY) == 1
    assert moved.startswith("이 제품을 써도 되는지와 사용 후 피부 반응은 이브가 판단할 수 없어요. 보고 있는 검사용 제품의 전성분 기준이에요.")
    assert "• 향료: 표기돼 있어요\n• 알레르기 유발 성분: 4개 표기" in moved


def test_consult_already_at_end_or_missing_is_unchanged():
    ending = "판단할 수 없어요.\n\n• 향료: 표기돼 있어요\n\n" + service.MUST_SAY
    assert service.move_consult_to_end(ending) == ending
    assert service.move_consult_to_end("상담 문장이 없는 답이에요.") == "상담 문장이 없는 답이에요."


def test_caution_list_lines_are_must_say_when_two_or_more(facts):
    """08 보고서 8-3(29번): 주의 답 목록이 2줄 이상이면 각 줄이 필수 문장이라 Gemini가 목록을 통째로 빼지 못해요."""
    item = service.product_facts_item(facts, "여드름 피부인데 이거 쓰면 트러블 나?", "screen")
    bullets = [l[2:] for l in item["answer"].splitlines() if l.startswith("• ")]
    assert len(bullets) >= 2 and all(b in item["must_say"] for b in bullets)
    assert service.output_guard.validate_output(
        item["answer"], answer_class=item["answer_class"], facts=item["facts"], must_say=item["must_say"],
        limits=item["limits"]).ok

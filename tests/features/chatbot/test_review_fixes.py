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
    assert service.ALLERGEN_LIMIT in item["answer"]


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
    for omitted in ["보고 있는 검사용 제품의 전성분 기준이에요.", "기능성: 미백"]:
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
    assert "제품 성분·안전성 확인" in res["answer"]
    assert "제품 비교" in res["answer"]
    assert "추천하지 않으며" in res["answer"]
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
    assert res["answer_class"] == "cannot_confirm"
    assert "배합 목적" in res["answer"]
    assert "확인하지 못했어요" not in res["answer"]  # 제품 미발견 오류가 아님
    assert len(res["actions"]) == 1
    assert res["actions"][0]["key"] == "ingredient_dictionary"
    assert res["actions"][0]["url"] == "/ingredients/87"


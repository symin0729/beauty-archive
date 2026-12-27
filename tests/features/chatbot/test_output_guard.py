"""이브 답변 검사기 (planning/10 §8.4·§8.8, v1.9 결정)."""

import json

import pytest
from sqlalchemy import text

from backend.common.db import SessionLocal
from backend.features.chatbot import service
from backend.features.chatbot.tools import search_my_vanity
from backend.features.chatbot.validators.output_guard import save_violations, validate_output
from tests.real_db import requires_real_db

Q3_MUST = "질환·임신 중 사용 여부는 전문의·약사 또는 브랜드 고객센터로 확인해 주세요."


def check(text, **kw):
    kw.setdefault("answer_class", "factual")
    kw.setdefault("facts", {})
    return validate_output(text, **kw)


def test_banned_words_including_negation_and_spacing():
    for t in ("이 성분은 안전해요.", "안전하지 않다고 볼 수는 없어요.", "위 험 성분이에요.", "무향 제품이에요."):
        assert not check(t).ok, t
    assert "banned:위험" in check("위 험 성분이에요.").violations


def test_must_say_and_caution_escape():
    r = check("향료가 표기돼 있어요.", answer_class="caution", must_say=[Q3_MUST])
    assert "missing_caution_escape" in r.violations and any(v.startswith("missing_must_say") for v in r.violations)
    assert check(f"향료가 표기돼 있어요. {Q3_MUST}", answer_class="caution", must_say=[Q3_MUST]).ok


def test_numbers_only_from_facts_no_free_pass():
    """v1.9: 골격의 무조건 허용 숫자(5 등)를 뺐다 → 틀린 '5개'를 잡는다."""
    facts = {"matched_products": 6, "vanity_count": 8, "overlap_rate": 0.22}
    assert check("8개 중 6개에 있어요.", facts=facts).ok
    assert check("성분 22%가 겹쳐요.", facts=facts).ok
    assert check("5개에 있어요.", facts=facts).violations == ["unknown_number:5"]
    assert check("기준: 2026-12-11", facts=facts, limits=["기준: 뷰티 아카이브 v9 (2026-12-11)"]).ok


def test_ingredient_names_strict():
    """v1.9 엄격: facts·질문에 없는 성분 이름은 실패 (사전에 있는 이름이어도)."""
    facts = {"allergens": [{"name": "리모넨"}], "product": {"name": "달바 비타 캡슐 세럼 나이아신아마이드 5퍼센트"}}
    dictionary = ["레티놀", "리모넨", "나이아신아마이드", "글리세린"]
    assert check("달바 비타 캡슐 세럼 나이아신아마이드 5퍼센트에 리모넨이 표기돼 있어요.", facts=facts, dictionary=dictionary).ok
    bad = check("레티놀이 들어 있어요.", facts=facts, dictionary=dictionary)
    assert bad.violations == ["unknown_ingredient:레티놀"]
    assert check("레티놀은 확인되지 않았어요.", facts=facts, dictionary=dictionary, asked_ingredients=["레티놀"]).ok
    assert "unknown_ingredient:바다포도추출물" in check("바다포도추출물이 있어요.", facts=facts).violations


def test_cannot_confirm_overclaim_and_length():
    assert "overclaim_in_cannot_confirm:있어요" in check("향료가 있어요.", answer_class="cannot_confirm").violations
    assert check("그 제품은 확인하지 못했어요.", answer_class="cannot_confirm").ok
    assert "too_long" in check("가" * 701).violations
    assert "must_not_claim:사용 가능" in check("사용 가능해요.").violations


@pytest.fixture(scope="module")
def dictionary():
    db = SessionLocal()
    try:
        return [k for k in search_my_vanity.load_ingredient_names(db)]
    finally:
        db.close()


TEMPLATE_CASES = [  # (질문, 추가 요청값, 질문한 성분)
    ("내 화장대에 나이아신아마이드 든 거 찾아줘", {}, ["나이아신아마이드"]),
    ("내 화장대에 레티놀 든 거", {}, ["레티놀"]),
    ("이 앰플이랑 내 화장대 앰플 뭐가 겹쳐?", {"product_id": 1095}, []),
    ("뭐가 겹쳐?", {"product_id": 1095, "compare_product_id": 1775}, []),
    ("지루성 피부염이나 임산부가 써도 안전해?", {"product_id": 1095}, []),
    ("성분 알려줘", {"product_id": 1095}, []),
    ("오일 있어?", {"product_id": 1775}, []),
    ("기능성 뭐야?", {"product_id": 945}, []),
    ("바다포도 앰플 향료 있어?", {}, []),
    ("루틴 분석 어디서 봐?", {}, []),
    ("성분사전은 어디서 봐?", {}, []),
]


@requires_real_db
@pytest.mark.parametrize("message,extra,asked", TEMPLATE_CASES)
def test_every_template_answer_passes_guard(monkeypatch, dictionary, message, extra, asked):
    """v1.9: 템플릿은 실제 응답에서는 검사하지 않지만, 검사에 실패하면 안 된다 (대신 나가는 문장이라서)."""
    monkeypatch.setenv("CHATBOT_MODE", "template")
    monkeypatch.setattr(search_my_vanity, "vanity_product_ids",
                        lambda db, uid: (list(search_my_vanity.DEMO_VANITY_PRODUCT_IDS), "user"))
    db = SessionLocal()
    try:
        body = service.answer(message, None, db=db, **extra)
    finally:
        db.close()
    assert body["mode"] == "template"
    r = validate_output(body["answer"], answer_class=body["answer_class"], facts=body["facts"],
                        must_say=body["must_say"], limits=body["limits"], dictionary=dictionary,
                        asked_ingredients=asked)
    assert r.ok, (message, r.violations, body["answer"])


def test_save_violations_writes_log_without_personal_data(db_session):
    db = db_session()
    save_violations(db, intent="sensitive_check", answer_class="caution", model="gemini-test", variant=None,
                    violations=["banned:안전"], data_version="d", rule_version="r")
    row = db.execute(text("SELECT * FROM chat_guard_log")).mappings().one()
    assert json.loads(row["violations"]) == ["banned:안전"] and row["intent"] == "sensitive_check"
    assert "user_id" not in row.keys()


@pytest.mark.parametrize("answer", [
    "공식 자료로 확인한 내용을 알려드릴게요.", "공식 사이트에서 확인했어요.",
    "공 식 자 료 로 확 인 한 내용이에요.", "임상 자료를 검토했어요.",
])
def test_unperformed_source_review_claim_is_rejected(answer):
    assert "unsupported_source_claim" in check(answer).violations


@pytest.mark.parametrize("answer", [
    "등록된 자료로는 확인할 수 없어요.", "공식 자료로는 확인할 수 없어요.",
    "공식 자료가 없어 확인하지 못했어요.", "브랜드 고객센터로 확인해 주세요.",
])
def test_uncertainty_and_confirmation_guidance_are_allowed(answer):
    assert check(answer, answer_class="cannot_confirm").ok


def test_empty_model_answer_is_rejected():
    assert "empty_answer" in check("  ").violations

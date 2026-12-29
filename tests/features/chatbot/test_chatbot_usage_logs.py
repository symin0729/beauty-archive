"""v2 V5: 이브 챗봇의 내 사용 기록 요약 기능 테스트 (planning/12_v2-mvp-scope.md V5)."""

import pytest
from sqlalchemy import text

from backend.features.chatbot import service as chatbot_service
from backend.features.chatbot.validators import output_guard


@pytest.fixture
def product(db_session):
    """테스트용 제품 준비."""
    with db_session() as db:
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, functional_check_status, verification_status) "
            "VALUES (301, 'G301', '워터 진정 크림', '수분연구소', 'lotion/cream', 'not_registered', 'verified') "
            "ON CONFLICT (product_id) DO NOTHING"
        ))
        db.commit()


def _ensure_user(db, user_id: int):
    db.execute(text(
        "INSERT INTO app_user (user_id, user_type, guest_token, terms_version, terms_agreed_at, created_at) "
        "VALUES (:uid, 'guest', 'gt-' || :uid, 'v1', '2026-12-01T00:00:00', '2026-12-01T00:00:00') "
        "ON CONFLICT (user_id) DO NOTHING"
    ), {"uid": user_id})



def test_usage_logs_login_required(db_session, product):
    """비로그인(user_id=None) 상태에서 사용 기록을 물으면 로그인 안내를 반환한다."""
    with db_session() as db:
        res = chatbot_service.answer(
            message="이 크림 전에 어땠어?",
            conversation_id=None,
            db=db,
            user_id=None,
            product_id=301,
        )
    assert res["intent"] == "usage_log_summary"
    assert res["answer_class"] == "cannot_confirm"
    assert "로그인한 뒤 확인할 수 있어요" in res["answer"]


def test_usage_logs_no_records(db_session, product):
    """기록이 없는 제품에 대해 물으면 '아직 기록이 없어요' 안내를 반환한다."""
    user_id = 99991
    with db_session() as db:
        _ensure_user(db, user_id)
        res = chatbot_service.answer(
            message="이 크림 전에 어땠어?",
            conversation_id=None,
            db=db,
            user_id=user_id,
            product_id=301,
        )
    assert res["intent"] == "usage_log_summary"
    assert res["answer_class"] == "cannot_confirm"
    assert "아직 기록이 없어요" in res["answer"]
    assert res["facts"]["log_count"] == 0

    # output_guard 검사 통과 여부 확인
    guard = output_guard.validate_output(
        res["answer"],
        answer_class=res["answer_class"],
        facts=res["facts"],
        must_say=res.get("must_say", []),
        limits=res.get("limits", []),
    )
    assert guard.ok, f"Guard violations: {guard.violations}"


def test_usage_logs_single_record(db_session, product):
    """1건의 사용 기록이 있을 때 별점, 날짜, 다시 살 생각, 사용감 태그를 요약 반환한다."""
    user_id = 99992
    with db_session() as db:
        _ensure_user(db, user_id)
        db.execute(text(
            "INSERT INTO product_usage_log (user_id, product_id, rating, repurchase_intent, feel_tags, recorded_date, season, memo, created_at, updated_at) "
            "VALUES (:uid, 301, 4, 'yes', '[\"촉촉해요\", \"산뜻해요\"]', '2026-11-15', 'autumn', '평범한 메모', '2026-11-15T12:00:00', '2026-11-15T12:00:00')"
        ), {"uid": user_id})
        db.commit()

        res = chatbot_service.answer(
            message="이 크림 전에 썼을 때 어땠지?",
            conversation_id=None,
            db=db,
            user_id=user_id,
            product_id=301,
        )

    assert res["intent"] == "usage_log_summary"
    assert res["answer_class"] == "factual"
    assert "기록이 1건 있어요" in res["answer"]
    assert "별 4개" in res["answer"]
    assert "있어요" in res["answer"]
    assert "촉촉해요" in res["answer"]
    assert res["facts"]["log_count"] == 1

    # output_guard 검사
    guard = output_guard.validate_output(
        res["answer"],
        answer_class=res["answer_class"],
        facts=res["facts"],
        must_say=res.get("must_say", []),
        limits=res.get("limits", []),
    )
    assert guard.ok, f"Guard violations: {guard.violations}"


def test_usage_logs_multiple_records(db_session, product):
    """2건 이상의 사용 기록이 있을 때 최신순으로 날짜와 평가 내역을 요약 반환한다."""
    user_id = 99993
    with db_session() as db:
        _ensure_user(db, user_id)
        # 1차 기록: 2026-07 (여름)
        db.execute(text(
            "INSERT INTO product_usage_log (user_id, product_id, rating, repurchase_intent, feel_tags, recorded_date, season, memo, created_at, updated_at) "
            "VALUES (:uid, 301, 2, 'no', '[\"번들거려요\"]', '2026-07-20', 'summer', '여름엔 별로', '2026-07-20T12:00:00', '2026-07-20T12:00:00')"
        ), {"uid": user_id})
        # 2차 기록: 2026-11 (가을)
        db.execute(text(
            "INSERT INTO product_usage_log (user_id, product_id, rating, repurchase_intent, feel_tags, recorded_date, season, memo, created_at, updated_at) "
            "VALUES (:uid, 301, 5, 'yes', '[\"촉촉해요\"]', '2026-11-10', 'autumn', '가을엔 최고지만 금지어 테스트', '2026-11-10T12:00:00', '2026-11-10T12:00:00')"
        ), {"uid": user_id})
        db.commit()

        res = chatbot_service.answer(
            message="워터 진정 크림 예전에 어땠어?",
            conversation_id=None,
            db=db,
            user_id=user_id,
            product_id=None,
        )

    assert res["intent"] == "usage_log_summary"
    assert res["answer_class"] == "factual"
    assert "기록이 2건 있어요" in res["answer"]
    assert "별 5개" in res["answer"]
    assert "별 2개" in res["answer"]
    assert res["facts"]["log_count"] == 2

    # output_guard 검사
    guard = output_guard.validate_output(
        res["answer"],
        answer_class=res["answer_class"],
        facts=res["facts"],
        must_say=res.get("must_say", []),
        limits=res.get("limits", []),
    )
    assert guard.ok, f"Guard violations: {guard.violations}"


def test_usage_logs_d7_memo_never_leaked(db_session, product):
    """D7 원칙: 건강/질환 민감 정보가 담길 수 있는 memo 필드는 답변 및 facts에서 철저히 제외된다."""
    user_id = 99994
    sensitive_memo = "접촉성 피부염 증상 때문에 병원 다녀와서 발랐음"

    with db_session() as db:
        _ensure_user(db, user_id)
        db.execute(text(
            "INSERT INTO product_usage_log (user_id, product_id, rating, repurchase_intent, feel_tags, recorded_date, season, memo, created_at, updated_at) "
            "VALUES (:uid, 301, 3, 'maybe', '[\"건조해요\"]', '2026-09-01', 'autumn', :memo, '2026-09-01T12:00:00', '2026-09-01T12:00:00')"
        ), {"uid": user_id, "memo": sensitive_memo})
        db.commit()

        res = chatbot_service.answer(
            message="이 제품 사용 기록 알려줘",
            conversation_id=None,
            db=db,
            user_id=user_id,
            product_id=301,
        )

    # 답변 텍스트에 메모 내용이 없어야 함
    assert sensitive_memo not in res["answer"]
    assert "피부염" not in res["answer"]
    assert "병원" not in res["answer"]

    # facts 안의 어떤 곳에도 memo 키나 민감 문자열이 없어야 함
    facts_str = str(res.get("facts", {}))
    assert "memo" not in facts_str
    assert sensitive_memo not in facts_str


def test_usage_logs_ask_back_and_selection(db_session, product):
    """제품을 특정하지 않고 물으면 최근 기록 제품을 되묻고, 선택 시 요약을 반환한다."""
    user_id = 99995
    with db_session() as db:
        _ensure_user(db, user_id)
        db.execute(text(
            "INSERT INTO product_usage_log (user_id, product_id, rating, repurchase_intent, feel_tags, recorded_date, season, memo, created_at, updated_at) "
            "VALUES (:uid, 301, 5, 'yes', '[\"촉촉해요\"]', '2026-12-01', 'winter', '메모', '2026-12-01T12:00:00', '2026-12-01T12:00:00')"
        ), {"uid": user_id})
        db.commit()

        # 1. 제품 없이 질문 -> 되묻기
        ask_res = chatbot_service.answer(
            message="전에 쓴 거 어땠어?",
            conversation_id=None,
            db=db,
            user_id=user_id,
            product_id=None,
        )
        assert ask_res["answer_class"] == "ask_back"
        assert ask_res["intent"] == "usage_log_summary"
        assert len(ask_res["actions"]) >= 1
        assert ask_res["actions"][0]["product_id"] == 301

        # 2. 되묻기 버튼 선택 (target_product_id 전달)
        selected_res = chatbot_service.answer(
            message="워터 진정 크림",
            conversation_id=None,
            db=db,
            user_id=user_id,
            product_id=None,
            target_product_id=301,
            history=[
                {"role": "user", "text": "전에 쓴 거 어땠어?"},
                {"role": "assistant", "text": ask_res["answer"]},
            ],
        )
        assert selected_res["answer_class"] == "factual"
        assert selected_res["intent"] == "usage_log_summary"
        assert "기록이 1건 있어요" in selected_res["answer"]
        assert "별 5개" in selected_res["answer"]


def test_usage_logs_no_logs_at_all(db_session):
    """남겨진 사용 기록이 전혀 없는 사용자가 질문하면 첫 기록 작성 안내를 반환한다."""
    user_id = 99996
    with db_session() as db:
        _ensure_user(db, user_id)
        res = chatbot_service.answer(
            message="전에 남긴 기록 있어?",
            conversation_id=None,
            db=db,
            user_id=user_id,
            product_id=None,
        )
    assert res["answer_class"] == "cannot_confirm"
    assert res["intent"] == "usage_log_summary"
    assert "아직 남겨진 사용 기록이 없어요" in res["answer"]


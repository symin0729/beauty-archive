"""다이어리(아카이브) 기능 단위 및 통합 테스트.

- 비회원 및 회원 접근성 검증
- 최소 1개 입력 유효성 검사 (빈 기록 저장 불가)
- 피부 컨디션 복수 선택 지원
- 아침/저녁 독립 루틴 체크
- 사용 제품 선택 및 연결
- 당일 중복 생성 방지 (UPSERT)
- 과거 기록 조회, 상세, 수정, 삭제
- 타 사용자 간 권한 격리 (IDOR 방지)
- 비회원 -> 회원 승격(In-place Upgrade) 시 데이터 보존 검증
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from backend.common.auth import GUEST_COOKIE, MEMBER_COOKIE, sign_member_id
from backend.features.auth import service as auth_service


def test_diary_empty_record_validation(guest_client):
    """아무것도 입력/선택하지 않은 경우 422 또는 INVALID_REQUEST 발생 검증."""
    resp = guest_client.post(
        "/api/diary",
        json={
            "skin_conditions": [],
            "morning_routine_completed": False,
            "evening_routine_completed": False,
            "selected_product_ids": [],
            "memo": "",
        },
    )
    assert resp.status_code in (400, 422)
    assert "최소 1개" in resp.text


def test_diary_create_and_today_record(guest_client):
    """기록 생성 및 오늘 기록 조회 테스트."""
    # 1. 오늘 기록 처음엔 없음
    resp = guest_client.get("/api/diary/today")
    assert resp.status_code == 200
    assert resp.json() is None

    # 2. 기록 생성
    payload = {
        "skin_conditions": ["calm", "sensitive"],
        "morning_routine_completed": True,
        "evening_routine_completed": False,
        "selected_product_ids": [],
        "memo": "오후에 살짝 당김이 있었어요.",
    }
    create_resp = guest_client.post("/api/diary", json=payload)
    assert create_resp.status_code == 200
    data = create_resp.json()
    assert data["id"] > 0
    assert data["skin_conditions"] == ["calm", "sensitive"]
    assert data["morning_routine_completed"] is True
    assert data["evening_routine_completed"] is False
    assert data["memo"] == "오후에 살짝 당김이 있었어요."

    # 3. 오늘 기록 다시 조회하면 반환
    today_resp = guest_client.get("/api/diary/today")
    assert today_resp.status_code == 200
    today_data = today_resp.json()
    assert today_data["id"] == data["id"]
    assert today_data["memo"] == "오후에 살짝 당김이 있었어요."


def test_diary_upsert_same_day(guest_client):
    """같은 날짜에 다시 저장하면 새 레코드가 생기지 않고 기존 레코드가 갱신됨."""
    # 첫 번째 저장
    r1 = guest_client.post(
        "/api/diary",
        json={"skin_conditions": ["calm"], "memo": "첫 번째 메모"},
    )
    assert r1.status_code == 200
    id1 = r1.json()["id"]

    # 두 번째 저장 (당일 수정)
    r2 = guest_client.post(
        "/api/diary",
        json={"skin_conditions": ["dry", "trouble"], "memo": "수정된 메모"},
    )
    assert r2.status_code == 200
    id2 = r2.json()["id"]

    # ID가 동일해야 함 (중복 생성 방지)
    assert id1 == id2
    assert r2.json()["skin_conditions"] == ["dry", "trouble"]
    assert r2.json()["memo"] == "수정된 메모"

    # 목록 조회 시 1건만 존재
    hist = guest_client.get("/api/diary/history").json()
    assert hist["total_count"] == 1


def test_diary_history_detail_update_delete(guest_client):
    """과거 기록 목록, 상세, 수정, 삭제 사이클 검증."""
    # 과거 날짜로 2개 레코드 생성
    p1 = {
        "record_date": "2026-12-20",
        "skin_conditions": ["dry"],
        "memo": "12월 20일 기록",
    }
    p2 = {
        "record_date": "2026-12-22",
        "skin_conditions": ["sensitive"],
        "morning_routine_completed": True,
        "evening_routine_completed": True,
        "memo": "12월 22일 기록",
    }
    r1 = guest_client.post("/api/diary", json=p1).json()
    r2 = guest_client.post("/api/diary", json=p2).json()

    # 1. 목록 조회 (최신순: 22일 -> 20일)
    hist = guest_client.get("/api/diary/history").json()
    assert hist["total_count"] >= 2
    dates = [r["record_date"] for r in hist["records"][:2]]
    assert dates == ["2026-12-22", "2026-12-20"]

    # 2. 상세 조회
    detail = guest_client.get(f"/api/diary/{r1['id']}").json()
    assert detail["id"] == r1["id"]
    assert detail["memo"] == "12월 20일 기록"

    # 3. 수정 (PUT)
    update_payload = {
        "skin_conditions": ["calm"],
        "morning_routine_completed": False,
        "evening_routine_completed": True,
        "memo": "12월 20일 수정된 메모",
    }
    updated = guest_client.put(f"/api/diary/{r1['id']}", json=update_payload).json()
    assert updated["id"] == r1["id"]
    assert updated["skin_conditions"] == ["calm"]
    assert updated["memo"] == "12월 20일 수정된 메모"

    # 4. 삭제 (DELETE)
    del_resp = guest_client.delete(f"/api/diary/{r1['id']}")
    assert del_resp.status_code == 204

    # 다시 조회 시 404
    get_after_del = guest_client.get(f"/api/diary/{r1['id']}")
    assert get_after_del.status_code == 404


def test_diary_cross_user_isolation(client, db_session):
    """다른 사용자의 다이어리 기록에 접근/수정/삭제 불가 검증."""
    # 사용자 A (Guest 1)
    client_a = TestClient(client.app)
    client_a.post("/start", data={"agree_terms": "on", "age_confirmed": "on"})
    res_a = client_a.post("/api/diary", json={"memo": "A의 비밀 일기"})
    assert res_a.status_code == 200
    rec_a = res_a.json()

    # 사용자 B (Guest 2)
    client_b = TestClient(client.app)
    client_b.post("/start", data={"agree_terms": "on", "age_confirmed": "on"})

    # B가 A의 기록 상세 조회 시도 -> 404
    r_get = client_b.get(f"/api/diary/{rec_a['id']}")
    assert r_get.status_code == 404

    # B가 A의 기록 수정 시도 -> 404
    r_put = client_b.put(f"/api/diary/{rec_a['id']}", json={"memo": "해킹 시도"})
    assert r_put.status_code == 404

    # B가 A의 기록 삭제 시도 -> 404
    r_del = client_b.delete(f"/api/diary/{rec_a['id']}")
    assert r_del.status_code == 404


def test_diary_guest_to_member_upgrade_retention(guest_client, db_session):
    """비회원이 다이어리를 작성한 뒤 소셜 로그인으로 승격해도 기록이 그대로 유지됨."""
    # 1. 비회원 상태로 기록 작성
    rec = guest_client.post(
        "/api/diary",
        json={
            "skin_conditions": ["calm", "dry"],
            "morning_routine_completed": True,
            "memo": "승격 전 비회원 기록",
        },
    ).json()

    # DB 세션에서 현재 비회원 user_id 확인
    with db_session() as db:
        token = guest_client.cookies[GUEST_COOKIE]
        from backend.common.auth import hash_token
        user_row = db.execute(
            text("SELECT user_id, user_type FROM app_user WHERE guest_token = :token"),
            {"token": hash_token(token)},
        ).first()
        assert user_row is not None
        guest_uid, user_type = user_row
        assert user_type == "guest"

        # 2. 소셜 로그인 In-place Upgrade 실행
        upgraded_uid, is_new = auth_service.upgrade_or_login(
            db, guest_uid, "kakao", "social_kakao_12345"
        )
        assert upgraded_uid == guest_uid
        assert is_new is True

    # 3. 클라이언트에 회원 쿠키 설정 (비회원 쿠키 제거)
    guest_client.cookies.delete(GUEST_COOKIE)
    guest_client.cookies.set(MEMBER_COOKIE, sign_member_id(guest_uid))

    # 4. 회원 신분으로 오늘 기록 및 과거 기록 조회 -> 그대로 조회 가능
    today = guest_client.get("/api/diary/today").json()
    assert today is not None
    assert today["id"] == rec["id"]
    assert today["memo"] == "승격 전 비회원 기록"
    assert today["skin_conditions"] == ["calm", "dry"]


def test_diary_page_render(guest_client):
    """GET /diary HTML 템플릿 렌더링 검증."""
    # 1. 초기 상태 렌더링
    res = guest_client.get("/diary")
    assert res.status_code == 200
    html = res.text
    assert "아카이브" in html
    assert "오늘의 기록" in html
    assert "지난 기록" in html
    assert "피부 컨디션 · 복수 선택" in html
    assert "루틴 완료" in html
    assert "오늘 사용한 제품 (선택)" in html
    assert "메모 (선택)" in html
    assert "임시저장" in html
    assert "기록 저장" in html

    # 2. 오늘 기록 생성 후 재조회 시 server-today-record 에 데이터 포함 확인
    guest_client.post("/api/diary", json={"memo": "테스트 렌더링 일기", "skin_conditions": ["calm"]})
    res_after = guest_client.get("/diary")
    assert res_after.status_code == 200
    import json
    import re
    match = re.search(r'<script id="server-today-record" type="application/json">\s*(.*?)\s*</script>', res_after.text, re.DOTALL)
    assert match is not None
    data = json.loads(match.group(1))
    assert data is not None
    assert data["memo"] == "테스트 렌더링 일기"
    assert data["skin_conditions"] == ["calm"]


def test_diary_update_empty_record_validation(guest_client):
    """PUT 수정 시에도 모든 항목이 비어있으면 400 에러 반환 검증."""
    # 1. 기존 유효 기록 생성
    created = guest_client.post(
        "/api/diary",
        json={"memo": "원래 기록 내용", "skin_conditions": ["dry"]},
    ).json()
    note_id = created["id"]

    # 2. 빈 데이터로 수정 시도 -> 실패해야 함
    empty_update = {
        "skin_conditions": [],
        "morning_routine_completed": False,
        "evening_routine_completed": False,
        "selected_product_ids": [],
        "memo": "   ",
    }
    resp = guest_client.put(f"/api/diary/{note_id}", json=empty_update)
    assert resp.status_code in (400, 422)
    assert "최소 1개" in resp.text

    # 3. 기존 데이터가 손상되지 않고 유지되는지 확인
    current = guest_client.get(f"/api/diary/{note_id}").json()
    assert current["memo"] == "원래 기록 내용"
    assert current["skin_conditions"] == ["dry"]


def test_diary_monthly_history_filtering(guest_client):
    """월별 필터링 파라미터(?month=YYYY-MM)에 따라 해당 월의 기록만 반환 검증."""
    # 서로 다른 월의 기록 생성
    guest_client.post("/api/diary", json={"record_date": "2026-10-15", "memo": "10월 기록"})
    guest_client.post("/api/diary", json={"record_date": "2026-11-02", "memo": "11월 기록 1"})
    guest_client.post("/api/diary", json={"record_date": "2026-11-20", "memo": "11월 기록 2"})
    guest_client.post("/api/diary", json={"record_date": "2026-12-05", "memo": "12월 기록"})

    # 11월 기록 조회 -> 2건만 조회
    resp_nov = guest_client.get("/api/diary/history?month=2026-11")
    assert resp_nov.status_code == 200
    data_nov = resp_nov.json()
    assert data_nov["total_count"] == 2
    for r in data_nov["records"]:
        assert r["record_date"].startswith("2026-11")

    # 10월 기록 조회 -> 1건만 조회
    resp_oct = guest_client.get("/api/diary/history?month=2026-10")
    assert resp_oct.status_code == 200
    data_oct = resp_oct.json()
    assert data_oct["total_count"] == 1
    assert data_oct["records"][0]["record_date"] == "2026-10-15"

    # 기록이 없는 월 조회 -> 0건
    resp_empty = guest_client.get("/api/diary/history?month=2025-01")
    assert resp_empty.status_code == 200
    assert resp_empty.json()["total_count"] == 0


def test_diary_invalid_or_deleted_product_ids(guest_client):
    """존재하지 않거나 삭제된 제품 ID가 포함되어도 500 에러 없이 정상 처리 검증."""
    payload = {
        "skin_conditions": ["sensitive"],
        "selected_product_ids": [9999999, -1, 0],
        "memo": "존재하지 않는 제품 선택 테스트",
    }
    resp = guest_client.post("/api/diary", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    # ID 배열은 저장되나, DB 조회 시 없는 제품은 selected_products에서 안전하게 필터링됨
    assert data["selected_product_ids"] == [9999999, -1, 0]
    assert isinstance(data["selected_products"], list)
    assert len(data["selected_products"]) == 0


def test_diary_date_endpoint_user_isolation(client):
    """GET /api/diary/date/{date_str} 엔드포인트의 사용자 격리 검증."""
    # 사용자 A
    client_a = TestClient(client.app)
    client_a.post("/start", data={"agree_terms": "on", "age_confirmed": "on"})
    res_a = client_a.post(
        "/api/diary",
        json={"record_date": "2026-12-15", "memo": "A의 12월 15일 일기"},
    )
    assert res_a.status_code == 200

    # 사용자 B
    client_b = TestClient(client.app)
    client_b.post("/start", data={"agree_terms": "on", "age_confirmed": "on"})

    # B가 해당 날짜 조회 시 A의 기록이 아닌 None(null) 반환
    res_b = client_b.get("/api/diary/date/2026-12-15")
    assert res_b.status_code == 200
    assert res_b.json() is None

    # A는 정상 조회 가능
    res_a_check = client_a.get("/api/diary/date/2026-12-15")
    assert res_a_check.status_code == 200
    assert res_a_check.json() is not None
    assert res_a_check.json()["memo"] == "A의 12월 15일 일기"


def test_diary_declined_skin_consent_still_allows_general_use(client):
    """선택 약관(피부 상태 정보 수집·이용)에 동의하지 않은 사용자도 일반 기록/아카이브 기능은 정상 이용 가능.
    단, 피부 상태 정보만 저장이 제한(공백 필터링)된다."""
    # 1. 선택 약관 동의 없이 필수 약관만으로 가입
    declined_client = TestClient(client.app)
    declined_client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"})

    # 2. 일반 루틴, 메모, 제품과 함께 피부 상태를 제출
    payload = {
        "morning_routine_completed": True,
        "evening_routine_completed": True,
        "memo": "선택 약관 미동의 사용자의 일반 기록",
        "skin_conditions": ["trouble", "redness"],
    }
    resp = declined_client.post("/api/diary", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["memo"] == "선택 약관 미동의 사용자의 일반 기록"
    assert data["morning_routine_completed"] is True
    # 피부 상태 정보는 저장되지 않고 빈 배열로 제한됨
    assert data["skin_conditions"] == []


def test_diary_declined_skin_consent_only_skin_conditions_rejected(client):
    """선택 약관 미동의 사용자가 다른 내용 없이 피부 상태 정보만 단독으로 저장 시도하면 동의 필요 안내 반환."""
    declined_client = TestClient(client.app)
    declined_client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"})

    payload = {
        "skin_conditions": ["trouble", "redness"],
        "morning_routine_completed": False,
        "evening_routine_completed": False,
        "memo": "",
    }
    resp = declined_client.post("/api/diary", json=payload)
    assert resp.status_code in (400, 422)
    assert "피부 상태 정보를 저장하려면 먼저 수집·이용 동의가 필요해요" in resp.text





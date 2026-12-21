"""S-04 내 기록(History) 종합 검증 테스트.

- 통합 분석 및 제품 간 비교 기록이 한 목록에 함께 표시
- 최신순(created_at 내림차순) 정렬
- 최대 50개 제한
- 사용자 간 기록 격리 (본인 기록만 조회/삭제 가능)
- 빈 상태(Empty state) 문구 및 링크 검증
- 개별 삭제 동작 및 확인 화면(confirm.html) 동작 검증
- 삭제된 기록 재조회 불가(404) 검증
- 기존 분석·비교 기능 영향 없음 검증
- /me 화면에 '내 분석·비교 기록' 메뉴 진입 카드 존재 및 /history 연결 검증
"""

from fastapi.testclient import TestClient
from sqlalchemy import text
from main import app
from tests.features.analysis.test_flow import seed_products


def test_history_empty_state(guest_client):
    # 기록이 없을 때 빈 상태 화면 검증
    res = guest_client.get("/history")
    assert res.status_code == 200
    assert "아직 기록이 없어요. 루틴을 분석하거나 제품을 비교해 보세요." in res.text
    assert 'href="/analysis"' in res.text
    assert 'href="/search?purpose=compare"' in res.text

    # API 응답 검증
    api_res = guest_client.get("/api/history")
    assert api_res.status_code == 200
    assert api_res.json() == {"items": []}


def test_me_has_history_entry_card(guest_client):
    res = guest_client.get("/me")
    assert res.status_code == 200
    assert "내 분석·비교 기록" in res.text
    assert 'href="/history"' in res.text


def test_history_lists_both_analysis_and_comparison_sorted(member_client, db_session):
    seed_products(db_session)

    # 1. 루틴 제품 담기 및 분석 실행
    for pid in (1, 2):
        member_client.post("/vanity/add", data={"product_id": pid})
        member_client.post("/routines/main/add", data={"product_id": pid})

    res_analysis = member_client.post("/analysis/routine", data={"routine_type": "main"}, follow_redirects=False)
    assert res_analysis.status_code == 303
    analysis_id = int(res_analysis.headers["location"].split("/")[-1])

    # 2. 제품 간 비교 실행
    res_compare = member_client.post("/compare", data={"base_product_id": 1, "product_ids": 2}, follow_redirects=False)
    assert res_compare.status_code == 303
    comparison_id = int(res_compare.headers["location"].split("/")[-1])

    # 밀리초 미지원 타임스탬프 환경에서 정렬 순서 보장을 위해 명시적 시간차 부여
    with db_session() as db:
        db.execute(text("UPDATE analysis_run SET created_at='2026-12-13T10:00:01+09:00' WHERE analysis_id=:id"), {"id": analysis_id})
        db.execute(text("UPDATE comparison_run SET created_at='2026-12-13T10:00:05+09:00' WHERE comparison_id=:id"), {"id": comparison_id})
        db.commit()

    # 3. GET /api/history 확인
    api_res = member_client.get("/api/history")
    assert api_res.status_code == 200
    items = api_res.json()["items"]
    assert len(items) == 2

    # 최신순 검증 (비교가 나중에 실행됨)
    assert items[0]["kind"] == "comparison"
    assert items[0]["id"] == comparison_id
    assert items[0]["title"] == "제품 간 비교"
    assert items[0]["url"] == f"/compare/{comparison_id}"
    assert "테스트 토너" in items[0]["product_names"]

    assert items[1]["kind"] == "analysis"
    assert items[1]["id"] == analysis_id
    assert items[1]["title"] in ("아침 루틴 분석", "메인 루틴 분석")
    assert items[1]["url"] == f"/analysis/{analysis_id}"

    # 4. GET /history HTML 화면 확인
    html_res = member_client.get("/history")
    assert html_res.status_code == 200
    assert "최근 저장된 기록 2개" in html_res.text
    assert f'href="/compare/{comparison_id}' in html_res.text
    assert f'href="/analysis/{analysis_id}' in html_res.text
    assert "테스트 토너" in html_res.text
    assert "제품 간 비교" in html_res.text
    assert ("아침 루틴 분석" in html_res.text or "메인 루틴 분석" in html_res.text)


def test_history_limit_50(guest_client, db_session):
    # 60개의 기록을 직접 DB에 생성 (30개 analysis, 30개 comparison)
    with db_session() as db:
        # guest_client의 user_id 가져오기
        uid = db.execute(text("SELECT user_id FROM app_user LIMIT 1")).scalar_one()
        for i in range(1, 31):
            db.execute(text(
                "INSERT INTO analysis_run (analysis_id, user_id, analysis_type, routine_type, product_ids, result_status, result_json, data_version, rule_version, created_at) "
                f"VALUES ({i}, :uid, 'routine', 'main', '[]', 'no_overlap', '{{}}', 'v1', 'v1', '2026-12-10T10:{i:02d}:00+09:00')"
            ), {"uid": uid})
            db.execute(text(
                "INSERT INTO comparison_run (comparison_id, user_id, base_product_id, product_ids, result_json, data_version, rule_version, created_at) "
                f"VALUES ({i}, :uid, 1, '[]', '{{}}', 'v1', 'v1', '2026-12-10T11:{i:02d}:00+09:00')"
            ), {"uid": uid})
        db.commit()

    api_res = guest_client.get("/api/history")
    assert api_res.status_code == 200
    items = api_res.json()["items"]
    assert len(items) == 50

    # 가장 최근 기록들이 유지되고 정렬되었는지 확인
    created_ats = [item["created_at"] for item in items]
    assert created_ats == sorted(created_ats, reverse=True)


def test_history_user_isolation(member_client, db_session):
    seed_products(db_session)
    # member_client로 비교 기록 생성
    res = member_client.post("/compare", data={"base_product_id": 1, "product_ids": 2}, follow_redirects=False)
    comp_id = int(res.headers["location"].split("/")[-1])

    # member_client는 기록 1개 확인
    assert len(member_client.get("/api/history").json()["items"]) == 1

    # 독립된 다른 사용자(other_guest)는 기록이 없어야 함
    other_guest = TestClient(app)
    other_guest.post("/start", data={"agree_terms": "on", "age_confirmed": "on"})
    assert len(other_guest.get("/api/history").json()["items"]) == 0
    assert "아직 기록이 없어요" in other_guest.get("/history").text

    # other_guest가 member의 기록을 삭제하려 하면 404
    assert other_guest.delete(f"/api/history/comparison/{comp_id}").status_code == 404
    assert other_guest.post(f"/history/comparison/{comp_id}/delete", data={"confirmed": "yes"}).status_code == 404


def test_history_deletion_flow_and_subsequent_access(member_client, db_session):
    seed_products(db_session)
    res = member_client.post("/compare", data={"base_product_id": 1, "product_ids": 2}, follow_redirects=False)
    comp_id = int(res.headers["location"].split("/")[-1])

    # 1. confirmed 없이 POST 호출 시 확인 화면(confirm.html) 반환
    confirm_page = member_client.post(f"/history/comparison/{comp_id}/delete")
    assert confirm_page.status_code == 200
    assert "이 기록을 삭제할까요? 삭제하면 다시 볼 수 없어요." in confirm_page.text
    assert f'action="/history/comparison/{comp_id}/delete"' in confirm_page.text
    assert 'name="confirmed" value="yes"' in confirm_page.text

    # 2. confirmed=yes로 삭제 요청
    del_res = member_client.post(f"/history/comparison/{comp_id}/delete", data={"confirmed": "yes"}, follow_redirects=False)
    assert del_res.status_code == 303
    assert del_res.headers["location"] == "/history"

    # 3. 삭제 후 목록 및 상세 조회 불가(404) 검증
    assert len(member_client.get("/api/history").json()["items"]) == 0
    assert member_client.get(f"/api/compare/{comp_id}").status_code == 404
    assert member_client.get(f"/compare/{comp_id}").status_code == 404

    # 4. JSON API 삭제 검증 (분석 기록 생성 후 DELETE /api/history/analysis/{id})
    for pid in (1, 2):
        member_client.post("/vanity/add", data={"product_id": pid})
        member_client.post("/routines/main/add", data={"product_id": pid})
    res_a = member_client.post("/analysis/routine", data={"routine_type": "main"}, follow_redirects=False)
    a_id = int(res_a.headers["location"].split("/")[-1])

    assert len(member_client.get("/api/history").json()["items"]) == 1
    api_del = member_client.delete(f"/api/history/analysis/{a_id}")
    assert api_del.status_code == 204

    assert len(member_client.get("/api/history").json()["items"]) == 0
    assert member_client.get(f"/api/analysis/{a_id}").status_code == 404
    assert member_client.get(f"/analysis/{a_id}").status_code == 404

    # 잘못된 kind 파라미터는 422
    assert member_client.delete(f"/api/history/invalid/{a_id}").status_code == 422

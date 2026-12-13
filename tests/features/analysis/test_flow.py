"""AC-04·06·09·10·14·20·22: 실제 화면 흐름과 저장 결과 보호."""
from fastapi.testclient import TestClient
from sqlalchemy import text
from main import app
from backend.features.analysis.service import overlap_report


def seed_products(db_session):
    with db_session() as db:
        db.execute(text("INSERT INTO product (product_id,goods_no,product_name,brand,category,ingredients_raw,functional_check_status,verification_status,product_version) VALUES (1,'test1','테스트 토너','테스트','toner','정제수, 글리세린','unconfirmed','verified','v1'),(2,'test2','테스트 크림','테스트','lotion/cream','정제수','unconfirmed','verified','v1'),(3,'test3','미확인 앰플','테스트','ampoule',NULL,'unconfirmed','manual_review','v1')"))
        db.execute(text("INSERT INTO ingredient (ingredient_id,standard_name) VALUES (1,'정제수'),(2,'글리세린')"))
        db.execute(text("INSERT INTO product_ingredient VALUES (1,1,'정제수',1,'mapped'),(1,2,'글리세린',2,'mapped'),(2,1,'정제수',1,'mapped')"))
        db.commit()


def test_connected_flow_and_snapshot(member_client, db_session):
    seed_products(db_session)
    # 프로필은 내 정보의 하위 메뉴, 검색 → 루틴 선택 → 화장대.
    assert '내 프로필' in member_client.get('/me').text
    assert 'href="/profile"' in member_client.get('/me').text
    assert '내 프로필' in member_client.get('/profile').text
    home = member_client.get('/analysis')
    assert home.status_code == 200 and '루틴에 제품을 2개 이상 추가하세요.' in home.text
    assert home.text.count('class="tab-label"') == 4
    assert '제품 간 비교</span>' in home.text
    for pid in (1, 2):
        assert member_client.get('/search?purpose=vanity').status_code == 200
        assert 'name="routine_types"' not in member_client.get(f'/vanity/add?product_id={pid}').text
        assert member_client.post('/vanity/add', data={'product_id':pid}, follow_redirects=False).status_code == 303
        assert member_client.post('/routines/main/add', data={'product_id':pid}, follow_redirects=False).status_code == 303
    assert '이 루틴 분석하기' in member_client.get('/vanity').text
    assert '메인 루틴 분석하기' in member_client.get('/analysis').text
    # AC-06: 조회만으로 계산·저장이 일어나지 않는다.
    with db_session() as db:
        assert db.execute(text('SELECT count(*) FROM analysis_run')).scalar_one() == 0
    response = member_client.post('/analysis/routine', data={'routine_type':'main'}, follow_redirects=False)
    assert response.status_code == 303
    assert '공통 성분' in member_client.get(response.headers['location']).text
    analysis = member_client.get('/api/analysis/1').json()
    assert analysis['routine_report']['result_status'] == 'overlap_found'
    assert analysis['routine_report']['common_ingredients']['items'][0]['product_ids'] == [1,2]
    assert analysis['routine_report']['functional_overlap']['status'] == 'pending'
    # 비교 선택 상태가 검색 후에도 남고 결과가 실제 템플릿으로 그려진다.
    selected = member_client.get('/search?purpose=compare&base_product_id=1&product_ids=2')
    assert selected.status_code == 200 and 'name="base_product_id" value="1"' in selected.text
    response = member_client.post('/compare', data={'base_product_id':1,'product_ids':2}, follow_redirects=False)
    assert response.status_code == 303
    page = member_client.get(response.headers['location'])
    assert page.status_code == 200 and 'facts-table' in page.text
    saved = member_client.get('/api/compare/1').json()
    assert [c['product']['product_id'] for c in saved['columns']] == [1,2]
    assert saved['shared_ingredient_ids'] == [1]  # 정제수만 두 제품에 (글리세린은 토너에만)
    with db_session() as db:
        db.execute(text("UPDATE product SET ingredients_raw='바뀐 전성분' WHERE product_id=1"))
        db.commit()
    assert member_client.get('/api/compare/1').json() == saved
    assert member_client.get('/api/analysis/1').json() == analysis
    # AC-22: 다른 사용자에게는 없는 결과와 같은 404.
    other = TestClient(app)
    other.post('/start', data={'agree_terms':'on','age_confirmed':'on'})
    assert other.get('/api/compare/1').status_code == 404
    assert other.get('/analysis/1').status_code == 404


def test_shared_ingredient_ids_counts_products_not_rows():
    """4-11 v2.0: 2개 이상 제품에 있는 번호만, 한 제품 안 중복은 한 번, 미연결 제외, 작은 번호 순."""
    from backend.features.analysis.service import shared_ingredient_ids
    col = lambda *ids: {"ingredients": [{"ingredient_id": i} for i in ids]}
    assert shared_ingredient_ids([col(5, 5, 1, None), col(9, None), col(1, 9)]) == [1, 9]
    assert shared_ingredient_ids([col(5, 5), col(None)]) == []


def test_overlap_counts_same_ingredient_twice_in_one_product_once():
    """J-7: 한 제품에 같은 성분이 두 번(예: 티타늄디옥사이드 + 티타늄디옥사이드(CI 77891))이어도 한 번으로 센다."""
    def fact(pid, *ings):
        return {"product": {"product_id": pid, "verification_status": "verified"}, "product_version": "v1",
                "ingredients_raw": "있음",
                "ingredients": [{"ingredient_id": i, "standard_name": n, "raw_ingredient_name": r, "mapping_status": "mapped"}
                                for i, n, r in ings]}
    tio2 = (96, "티타늄디옥사이드", "티타늄디옥사이드")
    tio2_ci = (96, "티타늄디옥사이드", "티타늄디옥사이드(CI 77891)")
    water = (1, "정제수", "정제수")
    # 한 제품 안에서만 두 번 → 겹침 아님
    alone = overlap_report([fact(1, tio2, tio2_ci, water), fact(2, water)])
    assert [i["ingredient_id"] for i in alone["common_ingredients"]["items"]] == [1]
    # 두 제품에 있으면 제품 번호는 한 번씩
    both = overlap_report([fact(1, tio2, tio2_ci), fact(2, tio2)])
    assert both["common_ingredients"]["items"] == [{"ingredient_id": 96, "standard_name": "티타늄디옥사이드", "product_ids": [1, 2]}]


def test_missing_data_and_invalid_selection(guest_client, db_session):
    seed_products(db_session)
    for body in ({'base_product_id':1,'product_ids':[1]}, {'base_product_id':1,'product_ids':[2,2]}, {'base_product_id':1,'product_ids':[]}):
        assert guest_client.post('/api/compare', json=body).status_code == 422
    assert guest_client.post('/api/compare', json={'base_product_id':1,'product_ids':[999]}).status_code == 404
    assert guest_client.post('/api/analysis/routine', json={'routine_type':'unknown'}).status_code == 422
    empty = guest_client.post('/api/analysis/routine', json={'routine_type':'main'}).json()
    assert empty['routine_report']['result_status'] == 'pending'
    assert empty['routine_report']['missing'][0]['reason'] == 'routine_empty'
    for pid in (1,2,3):
        guest_client.post('/api/vanity', json={'product_id':pid,'routine_types':['main']})
    partial = guest_client.post('/api/analysis/routine', json={'routine_type':'main'}).json()
    report = partial['routine_report']
    assert report['result_status'] == 'partial'
    assert report['common_ingredients']['items'][0]['standard_name'] == '정제수'
    assert any(m['reason']=='ingredients_missing' for m in report['missing'])
    assert '확인하지 못한 것' in guest_client.get(f"/analysis/{partial['analysis_id']}").text


def test_same_id_only_and_product_deduplication():
    def fact(pid, iid):
        return {'product':{'product_id':pid,'verification_status':'verified'},'product_version':'v1','ingredients_raw':'같은 이름',
                'ingredients':[{'ingredient_id':iid,'standard_name':'같은 이름','raw_ingredient_name':'같은 이름','mapping_status':'mapped'}]*2}
    # AC-04·14: 이름이 같아도 ID가 다르면 중복이 아니다. 한 제품 안 반복도 세지 않는다.
    report = overlap_report([fact(1,1),fact(2,2)])
    assert report['result_status'] == 'no_overlap'
    assert report['common_ingredients']['items'] == []
    report = overlap_report([fact(1,1),fact(2,1)])
    assert len(report['common_ingredients']['items']) == 1
    assert report == overlap_report([fact(1,1),fact(2,1)])

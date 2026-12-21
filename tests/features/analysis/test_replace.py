"""4-9 루틴 분석 #1·#2·#3: 한 단계 제품 A를 새 제품 B로 바꿔 분석 (실제 루틴은 그대로)."""
import json
import pytest
from sqlalchemy import text


@pytest.mark.parametrize('has_ingredients', [True, False])
def test_ac09_replace_distinguishes_unlisted_and_missing(guest_client, db_session, has_ingredients):
    """QA-04: 미표기와 전성분 미제공을 구분하고 성분 부재로 단정하지 않아요."""
    seed(db_session)
    put_routine(guest_client)
    if not has_ingredients:
        with db_session() as db:
            db.execute(text('UPDATE product SET ingredients_raw=NULL WHERE product_id=4'))
            db.commit()
    response = guest_client.post('/analysis/replace', data={'routine_type': 'day', 'category': 'toner', 'new_product_id': 4})
    assert response.status_code == 200
    assert '알레르기 유발 성분 없어요' not in response.text
    if has_ingredients:
        assert '향료 표기 없음' in response.text
        assert '알레르기 유발 성분 표기 없음' in response.text
    else:
        assert '정보 부족' in response.text


def seed(db_session):
    with db_session() as db:
        db.execute(text(
            "INSERT INTO product (product_id,goods_no,product_name,brand,category,ingredients_raw,functional_check_status,verification_status,product_version) VALUES "
            "(1,'t1','테스트 토너','테스트','toner','정제수, 글리세린','unconfirmed','verified','v1'),"
            "(4,'t4','나이아신 토너','테스트','toner','정제수, 나이아신아마이드(5%)','unconfirmed','verified','v1'),"
            "(5,'t5','나이아신 크림','테스트','lotion/cream','정제수, 나이아신아마이드','unconfirmed','verified','v1')"))
        db.execute(text("INSERT INTO ingredient (ingredient_id,standard_name) VALUES (1,'정제수'),(2,'글리세린'),(7,'나이아신아마이드')"))
        db.execute(text(
            "INSERT INTO product_ingredient VALUES (1,1,'정제수',1,'mapped'),(1,2,'글리세린',2,'mapped'),"
            "(4,1,'정제수',1,'mapped'),(4,2,'나이아신아마이드(5%)',7,'mapped'),(5,1,'정제수',1,'mapped'),(5,2,'나이아신아마이드',7,'mapped')"))
        # 열 순서: product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status
        # 기능성 고시 성분은 식약처 기능성 데이터의 주성분 칸에서 정해진다 (12-14)
        db.execute(text(
            "INSERT INTO functional_cosmetics_claim (product_id, functional_category_id, api_efficacy_text, active_ingredient, is_estimated, "
            "mapping_status, verification_status, taxonomy_version) VALUES (5, 'FT01', '미백', '나이아신아마이드', 0, 'mapped', 'verified', '1.0')"))
        db.commit()


def put_routine(client):
    for pid in (1, 5):
        assert client.post('/api/vanity', json={'product_id': pid, 'routine_types': ['main']}).status_code == 201


def test_replace_makes_three_reports_and_keeps_routine(guest_client, db_session):
    seed(db_session)
    put_routine(guest_client)
    res = guest_client.post('/api/analysis/replace', json={'routine_type': 'main', 'category': 'toner', 'new_product_id': 4})
    assert res.status_code == 200
    body = res.json()
    assert body['analysis_type'] == 'replace'
    assert body['replacement']['category'] == 'toner'
    assert body['replacement']['before_product']['product_id'] == 1
    assert body['replacement']['after_product']['product_id'] == 4
    # #1 지금 루틴: 정제수만 같음 → ⚪ / #2 토너를 바꾸면 나이아신아마이드가 두 제품에 → 🟠 (결정표 J1)
    assert body['routine_report']['result_status'] == 'no_overlap'
    assert body['replaced_report']['result_status'] == 'overlap_found'
    assert [p['product']['product_id'] for p in body['replaced_report']['products']] == [4, 5]
    ing = body['replaced_report']['functional_overlap']['ingredients'][0]
    assert ing['standard_name'] == '나이아신아마이드' and ing['product_ids'] == [4, 5]
    assert ing['raw_names'][0] == {'product_id': 4, 'raw_ingredient_name': '나이아신아마이드(5%)'}
    # #3 A·B 두 제품만, A가 기준
    pair = body['pair_comparison']
    assert pair['base_product_id'] == 1
    assert [c['product']['product_id'] for c in pair['columns']] == [1, 4]
    assert pair['shared_ingredient_ids'] == [1]
    # 실제 루틴은 그대로
    day = next(r for r in guest_client.get('/api/vanity').json()['routines'] if r['routine_type'] in ('day', 'main'))
    assert {s['category']: (s['product'] or {}).get('product_id') for s in day['steps']}['toner'] == 1
    # 저장: replace, A·B 번호, 상태는 #2 것. 다시 볼 때 그대로
    with db_session() as db:
        row = db.execute(text("SELECT analysis_type, replaced_product_id, new_product_id, result_status FROM analysis_run")).one()
    assert tuple(row) == ('replace', 1, 4, 'overlap_found')
    assert guest_client.get(f"/api/analysis/{body['analysis_id']}").json() == body
    assert guest_client.get(f"/analysis/{body['analysis_id']}").status_code == 200
    # 내 기록 제목
    title = guest_client.get('/api/history').json()['items'][0]['title']
    assert title == '아침 루틴 분석 (테스트 토너 → 나이아신 토너)'


def test_replace_invalid_requests(guest_client, db_session):
    seed(db_session)
    put_routine(guest_client)
    post = lambda **b: guest_client.post('/api/analysis/replace', json={'routine_type': 'main', 'category': 'toner', 'new_product_id': 4, **b})
    assert post(new_product_id=5).status_code == 422       # B 카테고리가 단계와 다름
    assert post(new_product_id=1).status_code == 422       # B가 A와 같음
    assert post(category='ampoule').status_code == 422     # 그 단계에 A가 없음
    assert post(category='mask').status_code == 422        # 없는 단계
    assert post(routine_type='sub1').status_code == 422    # 빈 루틴
    assert post(new_product_id=999).status_code == 404     # 없는 제품
    with db_session() as db:
        assert db.execute(text("SELECT count(*) FROM analysis_run")).scalar_one() == 0


def test_replace_pages(guest_client, db_session):
    seed(db_session)
    put_routine(guest_client)
    # S-02-1: 루틴·단계를 다 고르면 같은 카테고리 검색으로
    go = guest_client.get('/replace?routine_type=main&category=lotion/cream', follow_redirects=False)
    assert go.status_code == 303
    assert go.headers['location'] == '/search?purpose=replace&routine_type=main&category=lotion/cream'
    # 검색 카드의 [이 제품으로 바꿔 분석하기] → 결과 주소로
    res = guest_client.post('/analysis/replace', data={'routine_type': 'main', 'category': 'toner', 'new_product_id': 4}, follow_redirects=False)
    assert res.status_code == 303 and res.headers['location'].startswith('/analysis/')


def test_replace_page_asks_routine_then_product(guest_client, db_session):
    seed(db_session)
    put_routine(guest_client)
    html = guest_client.get('/replace?routine_type=main').text
    assert html.index('1. 루틴 선택') < html.index('2. 현재 제품 선택')
    assert '실제 화장대와 루틴은 바뀌지 않아요.' in html
    assert html.count('class="replace-products"') + html.count('replace-step replace-products') == 1  # 제품이 있는 루틴만
    assert '제품이 2개 이상인 루틴에서 바꿔 볼 수 있어요.' in html and '루틴 채우기' in html
    assert 'value="ampoule"' not in html  # 빈 단계는 고를 수 없으니 보여 주지 않는다


def test_search_shows_product_being_replaced(guest_client, db_session):
    seed(db_session)
    put_routine(guest_client)
    html = guest_client.get('/search?purpose=replace&routine_type=main&category=toner').text
    assert ('아침 루틴 · 토너 바꾸는 중' in html or '메인 루틴 · 토너 바꾸는 중' in html) and 'href="/replace?routine_type=main"' in html
    assert html.count('현재 사용 중인 제품') == 1  # 지금 제품은 다시 고를 수 없다
    # 빈 단계나 다른 목적의 검색에는 나오지 않는다
    for url in ('/search?purpose=replace&routine_type=main&category=ampoule', '/search?purpose=vanity&category=toner'):
        assert '바꾸는 중' not in guest_client.get(url).text


def test_replace_result_shows_new_routine_report_then_pair(guest_client, db_session):
    seed(db_session)
    put_routine(guest_client)
    saved = guest_client.post('/api/analysis/replace', json={'routine_type': 'main', 'category': 'toner', 'new_product_id': 4}).json()
    html = guest_client.get(f"/analysis/{saved['analysis_id']}").text
    assert '바꿔서 분석 요약' in html
    assert '루틴에서는' in html
    assert '토너만 놓고 보면' in html or '만 놓고 보면' in html
    assert '나이아신 토너' in html
    assert '두 토너 전성분 비교' in html or '전성분 비교' in html
    assert '화장대에 담기' in html


def test_replace_result_adds_new_product_to_vanity(guest_client, db_session):
    seed(db_session)
    put_routine(guest_client)
    saved = guest_client.post('/api/analysis/replace', json={'routine_type': 'main', 'category': 'toner', 'new_product_id': 4}).json()
    html = guest_client.get(f"/analysis/{saved['analysis_id']}").text
    form = html[html.index('id="rv-add-form"'):html.index('</form>', html.index('id="rv-add-form"'))]
    assert ('보유 화장품으로 추가하기' in form or '화장대에 담기' in form) and 'name="product_id" value="4"' in form
    assert '내 화장대로</a>' not in html
    before = guest_client.get('/api/vanity').json()
    res = guest_client.post('/vanity/add', data={'product_id': 4}, follow_redirects=False)
    assert res.status_code == 303 and res.headers['location'] == '/vanity'
    after = guest_client.get('/api/vanity').json()
    # 보유 제품만 하나 늘고 루틴은 그대로다
    assert after['vanity_count'] == before['vanity_count'] + 1 and after['routines'] == before['routines']
    # 루틴 분석 결과의 버튼은 그대로
    routine = guest_client.post('/api/analysis/routine', json={'routine_type': 'main'}).json()
    assert '내 화장대로</a>' in guest_client.get(f"/analysis/{routine['analysis_id']}").text


def test_replace_requires_two_products(guest_client, db_session):
    seed(db_session)
    guest_client.post('/api/vanity', json={'product_id': 1, 'routine_types': ['main']})
    page = guest_client.get('/replace?routine_type=main&category=toner', follow_redirects=False)
    assert page.status_code == 200
    assert '제품 1개를 더 추가해 주세요.' not in page.text
    assert ('value="day"  disabled' in page.text or 'value="main"  disabled' in page.text)
    assert 'replace-step replace-products' not in page.text
    for url, payload in [('/api/analysis/replace', {'json': {'routine_type': 'main', 'category': 'toner', 'new_product_id': 4}}),
                         ('/analysis/replace', {'data': {'routine_type': 'main', 'category': 'toner', 'new_product_id': 4}})]:
        assert guest_client.post(url, **payload).status_code == 422
    with db_session() as db:
        assert db.execute(text('SELECT count(*) FROM analysis_run')).scalar_one() == 0


def test_replace_search_detail_keeps_replacement_flow(guest_client, db_session):
    seed(db_session)
    html = guest_client.get('/products/4', params={
        'back_url': '/search?purpose=replace&routine_type=main&category=toner',
    }).text
    assert '이 제품 넣어 점검하기' in html
    assert '이 제품으로 비교하기' not in html
    assert 'name="routine_type" value="main"' in html
    assert 'name="category" value="toner"' in html
    assert 'name="new_product_id" value="4"' in html
    assert 'beauty_archive_search_url' not in html


def test_pair_comparison_returns_to_replacement_result(guest_client, db_session):
    from urllib.parse import urlsplit, parse_qs
    seed(db_session)
    put_routine(guest_client)
    result = guest_client.post('/api/analysis/replace', json={
        'routine_type': 'main', 'category': 'toner', 'new_product_id': 4,
    }).json()
    origin = f"/analysis/{result['analysis_id']}"
    html = guest_client.get(origin).text
    assert f'name="return_url" value="{origin}"' in html
    response = guest_client.post('/compare', data={
        'base_product_id': 1, 'product_ids': 4, 'return_url': origin,
    }, follow_redirects=False)
    target = response.headers['location']
    assert parse_qs(urlsplit(target).query)['return_url'] == [origin]
    comparison = guest_client.get(target).text
    assert f'href="{origin}"' in comparison

    # 외부 주소는 복귀 주소로 받지 않아요.
    response = guest_client.post('/compare', data={
        'base_product_id': 1, 'product_ids': 4, 'return_url': 'https://example.com',
    }, follow_redirects=False)
    assert 'return_url' not in response.headers['location']


def test_report_product_labels_follow_routine_order():
    from backend.features.analysis.pages import _enrich_functional_ingredients
    report = {
        'products': [
            {'product': {'product_id': 1, 'category': 'lotion/cream'}},
            {'product': {'product_id': 9, 'category': 'toner'}},
            {'product': {'product_id': 4, 'category': 'ampoule'}},
        ],
        'functional_overlap': {'groups': [{'function_name': '미백', 'product_ids': [1, 4, 9]}]},
    }
    _enrich_functional_ingredients(report, {})
    assert report['functional_overlap']['groups'][0]['product_ids'] == [9, 4, 1]

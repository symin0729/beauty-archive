"""4-9 루틴 분석 #1·#2·#3: 한 단계 제품 A를 새 제품 B로 바꿔 분석 (실제 루틴은 그대로)."""
import json
from sqlalchemy import text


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
    main = next(r for r in guest_client.get('/api/vanity').json()['routines'] if r['routine_type'] == 'main')
    assert {s['category']: (s['product'] or {}).get('product_id') for s in main['steps']}['toner'] == 1
    # 저장: replace, A·B 번호, 상태는 #2 것. 다시 볼 때 그대로
    with db_session() as db:
        row = db.execute(text("SELECT analysis_type, replaced_product_id, new_product_id, result_status FROM analysis_run")).one()
    assert tuple(row) == ('replace', 1, 4, 'overlap_found')
    assert guest_client.get(f"/api/analysis/{body['analysis_id']}").json() == body
    assert guest_client.get(f"/analysis/{body['analysis_id']}").status_code == 200
    # 내 기록 제목
    title = guest_client.get('/api/history').json()['items'][0]['title']
    assert title == '메인 루틴 분석 (테스트 토너 → 나이아신 토너)'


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
    assert html.index('1. 어떤 루틴에서 바꿀까요?') < html.index('2. 어떤 제품을 바꿔 볼까요?')
    assert '실제 화장대는 바뀌지 않아요.' in html
    assert html.count('class="replace-products"') + html.count('replace-step replace-products') == 1  # 제품이 있는 루틴만
    assert '서브 루틴 1: 등록된 제품이 없어 선택할 수 없어요.' in html and '/vanity?routine=sub1' in html
    assert 'value="ampoule"' not in html  # 빈 단계는 고를 수 없으니 보여 주지 않는다


def test_search_shows_product_being_replaced(guest_client, db_session):
    seed(db_session)
    put_routine(guest_client)
    html = guest_client.get('/search?purpose=replace&routine_type=main&category=toner').text
    assert '메인 루틴 · 토너 바꾸는 중' in html and 'href="/replace?routine_type=main"' in html
    assert html.count('현재 사용 중인 제품') == 1  # 지금 제품은 다시 고를 수 없다
    # 빈 단계나 다른 목적의 검색에는 나오지 않는다
    for url in ('/search?purpose=replace&routine_type=main&category=ampoule', '/search?purpose=vanity&category=toner'):
        assert '바꾸는 중' not in guest_client.get(url).text


def test_replace_result_shows_new_routine_report_then_pair(guest_client, db_session):
    seed(db_session)
    put_routine(guest_client)
    saved = guest_client.post('/api/analysis/replace', json={'routine_type': 'main', 'category': 'toner', 'new_product_id': 4}).json()
    html = guest_client.get(f"/analysis/{saved['analysis_id']}").text
    one, two = html.index('id="rv-routine"'), html.index('id="rv-pair"')
    assert html.index('>VS<') < html.index('실제 화장대는 바뀌지 않아요.') < html.index('role="tablist"') < one < two
    assert html.count('>VS<') == 1  # 두 제품 카드는 맨 위 한 번만
    # 탭 1. 바꾼 루틴: 고른 루틴 분석과 같은 리포트. 원래 제품(테스트 토너)은 없고 새 제품에 표시가 있다
    report = html[one:two]
    assert report.index('① 분석한 제품') < report.index('② 기능성 태그와 성분') < report.index('③ 전성분 비교')
    assert '나이아신 토너' in report and '테스트 토너' not in report and report.count('pill-new') == 1
    # 바꾼 뒤 겹치는 나이아신아마이드는 미백 태그와 한 묶음
    assert '[미백]' in report and '공통 기능성 성분' not in report
    # 탭 2. 두 제품 비교
    pair = html[two:]
    order = ['이런 점이 달라요', '전성분은 1개가 같아요', '성분 이름 보기', '비교 표 전체']
    places = [pair.index(text) for text in order]
    assert places == sorted(places)
    only_a = pair[pair.index('원래 쓰던 제품에만 든 성분'):pair.index('새 제품에만 든 성분')]
    only_b = pair[pair.index('새 제품에만 든 성분'):pair.index('두 제품에 모두 든 성분')]
    assert '글리세린' in only_a and '나이아신아마이드' not in only_a
    assert '나이아신아마이드(5%)' in only_b and '글리세린' not in only_b
    # 등록 여부를 아직 모르면 "다르다"나 "등록 없음"이라고 하지 않는다
    unknown = pair[pair.index('정보가 부족해 아직 비교할 수 없어요'):pair.index('두 제품이 같아요')]
    assert '식약처 등록 기능성' in unknown and '? 확인 전' in unknown and '등록 없음' not in unknown
    for word in ('추천', '더 좋', '#1', '#2', '#3'):
        assert word not in pair[:pair.index('비교 표 전체')]


def test_replace_result_adds_new_product_to_vanity(guest_client, db_session):
    seed(db_session)
    put_routine(guest_client)
    saved = guest_client.post('/api/analysis/replace', json={'routine_type': 'main', 'category': 'toner', 'new_product_id': 4}).json()
    html = guest_client.get(f"/analysis/{saved['analysis_id']}").text
    form = html[html.index('id="rv-add-form"'):html.index('</form>', html.index('id="rv-add-form"'))]
    assert '보유 화장품으로 추가하기' in form and 'name="product_id" value="4"' in form
    assert "'/vanity?routine=main#owned-toner'" in html and '내 화장대로</a>' not in html
    before = guest_client.get('/api/vanity').json()
    res = guest_client.post('/vanity/add', data={'product_id': 4}, follow_redirects=False)
    assert res.status_code == 303 and res.headers['location'] == '/vanity'
    after = guest_client.get('/api/vanity').json()
    # 보유 제품만 하나 늘고 루틴은 그대로다
    assert after['vanity_count'] == before['vanity_count'] + 1 and after['routines'] == before['routines']
    # 루틴 분석 결과의 버튼은 그대로
    routine = guest_client.post('/api/analysis/routine', json={'routine_type': 'main'}).json()
    assert '내 화장대로</a>' in guest_client.get(f"/analysis/{routine['analysis_id']}").text

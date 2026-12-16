"""화면 이동 중 검색·비교 선택 보존과 외부 돌아가기 주소 차단."""
from html import unescape
from tests.features.analysis.test_flow import seed_products


def test_navigation_preserves_context(guest_client, db_session):
    seed_products(db_session)
    search = guest_client.get('/search?purpose=vanity&q=테스트&page=1')
    # 화장대에 추가: 바로 저장하지 않고 골라 모은 뒤 [화장대 등록]으로 한 번에 등록한다
    assert 'data-pick-for-vanity data-product-id="1"' in search.text and 'id="pick-tray-submit"' in search.text
    # 빈 루틴 칸에서 왔으면 그 루틴에 바로 넣는 버튼만 보인다
    slot = guest_client.get('/search?purpose=vanity&category=toner&routine=sub1').text
    assert '+ 서브 루틴 1에 넣기' in slot and 'data-pick-for-vanity data-product-id' not in slot and 'id="pick-tray-submit"' not in slot
    back = '/search?purpose=vanity&q=테스트&page=2'
    page = guest_client.get('/vanity/add', params={'product_id': 1, 'return_to': back})
    assert f'href="{back}"' in unescape(page.text)
    assert 'aria-label="홈으로 가기"' in page.text
    for target in ('https://example.com/search', '//example.com/search', '/me', '/search\\evil', '/search\n'):
        page = guest_client.get('/vanity/add', params={'product_id': 1, 'return_to': target})
        assert 'href="/search?purpose=vanity" class="header-back"' in page.text
    comparison = guest_client.post('/compare', data={'base_product_id': 1, 'product_ids': 2})
    assert 'href="/search?purpose=compare&amp;base_product_id=1&amp;product_ids=2" class="header-back"' in comparison.text
    cancel = guest_client.post('/me/delete', data={'return_to': '/me'})
    assert 'href="/me"' in cancel.text
    cancel = guest_client.post('/me/delete', data={'return_to': 'https://example.com'})
    assert 'href="/profile"' in cancel.text


def test_search_catalog_only_after_query(guest_client, db_session):
    seed_products(db_session)
    initial = guest_client.get('/search?purpose=vanity')
    assert '검색어를 입력하거나 카테고리를 선택해 주세요.' in initial.text
    assert 'class="card search-result"' not in initial.text
    assert '테스트 토너' not in guest_client.get('/vanity').text
    results = guest_client.get('/search?purpose=vanity&q=테스트')
    assert '테스트 토너' in results.text
    assert 'class="card search-result"' in results.text
    assert '검색 결과' in results.text
    assert '찾는 제품이 아직 등록되지 않았어요.' in guest_client.get('/search?q=없는제품').text


def test_search_category_and_query_intersection(guest_client, db_session):
    seed_products(db_session)
    category = guest_client.get('/search?purpose=vanity&category=toner')
    assert '테스트 토너' in category.text
    assert '테스트 크림' not in category.text
    assert 'value="toner" selected' in category.text
    combined = guest_client.get('/search?purpose=compare&q=크림&category=toner')
    assert 'class="card search-result"' not in combined.text
    assert '찾는 제품이 아직 등록되지 않았어요.' in combined.text
    selected = guest_client.get('/search?purpose=compare&category=toner&base_product_id=2')
    assert 'name="base_product_id" value="2"' in selected.text
    assert '테스트 크림' in selected.text  # 검색 필터를 바꿔도 담은 제품은 남는다.
    assert 'category=toner' in selected.text


def test_integrated_search_field_and_product_panel(guest_client, db_session):
    seed_products(db_session)
    html = guest_client.get('/search?purpose=compare&q=테스트&base_product_id=1&product_ids=2').text
    field = html.split('<div class="integrated-search-field">', 1)[1].split('</div>', 1)[0]
    assert 'id="product-query"' in field and 'id="product-category"' in field
    panel = html.split('<section id="product-search-panel"', 1)[1].split('</form>', 1)[0]
    assert 'id="search-results"' in panel
    assert '테스트 토너' in panel
    assert 'id="search-results"' in html and html.count('id="search-results"') == 1
    assert '<dialog' not in html
    assert '선택한 제품 보기' not in html
    assert '검색어와 카테고리를 함께 사용할 수 있어요.' not in html
    assert '<noscript>' in html
    assert 'action="/compare"' in html.split('</form>', 1)[1]


def test_search_add_then_manage_routines_on_vanity(guest_client, db_session):
    seed_products(db_session)
    response = guest_client.post('/vanity/add', data={'product_id': 1, 'routine_types': ['main', 'sub1']}, follow_redirects=False)
    assert response.status_code == 303 and response.headers['location'] == '/vanity'
    data = guest_client.get('/api/vanity').json()
    assert data['vanity_count'] == 1
    assert all(routine['count'] == 0 for routine in data['routines'])
    assert guest_client.post('/routines/main/add', data={'product_id': 1}, follow_redirects=False).status_code == 303
    page = guest_client.get('/vanity').text
    assert '보유 제품' in page and '서브 1에 넣기' in page
    assert guest_client.post('/routines/sub1/add', data={'product_id': 1}, follow_redirects=False).status_code == 303
    routines = guest_client.get('/api/vanity').json()['routines']
    assert routines[0]['count'] == 1 and routines[1]['count'] == 1

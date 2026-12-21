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
    assert '+ 추가 루틴 1에 넣기' in slot and 'data-pick-for-vanity data-product-id' not in slot and 'id="pick-tray-submit"' not in slot
    back = '/search?purpose=vanity&q=테스트&page=2'
    page = guest_client.get('/vanity/add', params={'product_id': 1, 'return_to': back})
    assert f'href="{back}"' in unescape(page.text)
    assert 'aria-label="홈으로 가기"' in page.text
    for target in ('https://example.com/search', '//example.com/search', '/me', '/search\\evil', '/search\n'):
        page = guest_client.get('/vanity/add', params={'product_id': 1, 'return_to': target})
        assert 'href="/search?purpose=vanity" class="header-back"' in page.text
    comparison = guest_client.post('/compare', data={'base_product_id': 1, 'product_ids': 2})
    assert 'href="/search?purpose=compare&amp;from=compare-builder&amp;base_product_id=1&amp;product_ids=2" class="header-back"' in comparison.text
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
    assert '보유 제품' in page and '저녁 루틴' in page
    assert guest_client.post('/routines/sub1/add', data={'product_id': 1}, follow_redirects=False).status_code == 303
    routines = guest_client.get('/api/vanity').json()['routines']
    assert any(r['routine_type'] in ('day', 'main') and r['count'] == 1 for r in routines)
    assert any(r['routine_type'] in ('night', 'sub1') and r['count'] == 1 for r in routines)


def test_compare_builder_slots_and_search_return(guest_client, db_session):
    seed_products(db_session)
    empty = guest_client.get('/analysis?tab=compare')
    assert empty.status_code == 200
    assert empty.text.count('compare-empty-slot') == 3
    assert '제품 추가 후 비교하기' in empty.text
    assert '<button type="button" class="compare-selection-slot' not in empty.text
    assert 'id="compare-picker"' not in empty.text
    assert 'id="compare-add-and-continue"' in empty.text
    search = guest_client.get('/search?purpose=compare&from=compare-builder&q=테스트&base_product_id=1')
    assert search.status_code == 200
    import re
    links = re.findall(r'href="([^"]+)"', unescape(search.text))
    pick_url = next(url for url in links if url.startswith('/search?') and 'base_product_id=1' in url and 'product_ids=2' in url)
    picked_page = guest_client.get(pick_url)
    assert picked_page.status_code == 200
    assert 'name="base_product_id" value="1"' in picked_page.text
    assert 'name="product_ids" value="2"' in picked_page.text
    assert '제품 B' in picked_page.text
    assert '제품 C' in picked_page.text
    assert picked_page.text.index('aria-label="비교 담기 현황"') < picked_page.text.index('id="compare-owned-section"') < picked_page.text.index('aria-label="보유 제품 카테고리"')
    selected = guest_client.get('/analysis?tab=compare&selected=1&selected=2')
    assert selected.status_code == 200
    assert 'name="base_product_id" value="1"' in selected.text
    assert 'name="product_ids" value="2"' in selected.text
    assert selected.text.count('compare-empty-slot') == 1
    assert '제품 추가 후 비교하기' not in selected.text
    with db_session() as db:
        from sqlalchemy import text
        assert db.execute(text('SELECT count(*) FROM comparison_run')).scalar_one() == 0


def test_compare_search_catalog_and_owned_are_scoped(guest_client, db_session):
    seed_products(db_session)
    page = guest_client.get('/search?purpose=compare&from=compare-builder&category=toner')
    assert page.status_code == 200
    assert 'compare-basket card' in page.text
    assert 'id="compare-owned-section"' in page.text
    assert 'aria-label="보유 제품 카테고리"' in page.text
    assert 'data-owned-category=""' in page.text
    assert 'class="card search-result"' not in page.text
    assert '테스트 토너' not in page.text
    searched = guest_client.get('/search?purpose=compare&from=compare-builder&q=테스트')
    assert '테스트 토너' in searched.text
    initial = guest_client.get('/search?purpose=compare&from=compare-builder')
    assert 'id="recent-searches-section"' not in initial.text
    vanity = guest_client.get('/search?purpose=vanity&category=toner')
    assert 'compare-basket card' not in vanity.text
    assert 'id="compare-owned-section"' not in vanity.text


def test_compare_search_collapses_owned_and_filters_results(guest_client, db_session):
    seed_products(db_session)
    html = guest_client.get('/search?purpose=compare&from=compare-builder&q=테스트&base_product_id=1').text
    assert '<details class="compare-owned-disclosure">' in html
    assert 'aria-label="검색 결과 카테고리"' in html
    assert 'category=toner' in unescape(html)
    filtered = guest_client.get('/search?purpose=compare&from=compare-builder&q=테스트&category=toner&base_product_id=1')
    assert filtered.status_code == 200
    assert 'name="base_product_id" value="1"' in filtered.text
    initial = guest_client.get('/search?purpose=compare&from=compare-builder').text
    assert '<details class="compare-owned-disclosure">' not in initial


def test_vanity_search_all_category(guest_client, db_session):
    seed_products(db_session)
    html = guest_client.get('/search?purpose=vanity&view=all').text
    assert '테스트 토너' in html and '테스트 크림' in html
    assert '>전체</a>' in html
    assert "location.replace('/search?purpose=vanity&category=cleanser')" not in html


def test_empty_routines_keep_card_layout(guest_client):
    html = guest_client.get('/analysis?tab=routine').text
    assert html.count('class="card routine-overview') in (3, 4)
    assert 'analysis-welcome' not in html
    assert '<strong class="routine-empty-title">분석할 제품이 없어요.</strong>' in html
    assert '루틴에 제품을 2개 이상 추가해 주세요.' in html
    assert 'disabled>분석하기</button>' in html


def test_analysis_tab_defaults_to_compare(guest_client):
    """분석 탭(/analysis)에 진입했을 때 '내 루틴 점검'이 아닌 '제품 비교'가 기본 활성화된다."""
    html = guest_client.get('/analysis').text
    assert 'id="tab-btn-compare" data-subtab="compare" aria-controls="panel-compare" aria-selected="true"' in html
    assert 'class="analysis-subnav-btn is-active" id="tab-btn-compare"' in html
    assert 'id="tab-btn-routine" data-subtab="routine" aria-controls="panel-routine" aria-selected="false"' in html
    assert 'class="analysis-subnav-btn" id="tab-btn-routine"' in html
    assert '<div id="panel-compare" class="analysis-subtab-panel is-active" role="tabpanel"' in html
    assert '<div id="panel-routine" class="analysis-subtab-panel" role="tabpanel" aria-labelledby="tab-btn-routine" hidden>' in html


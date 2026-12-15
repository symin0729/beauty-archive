from fastapi.testclient import TestClient
from main import app

def test_search_ux_elements(guest_client, db_session):
    from tests.features.analysis.test_flow import seed_products
    seed_products(db_session)

    # 1. Test initial explore search page
    r_init = guest_client.get('/search?purpose=explore')
    assert r_init.status_code == 200
    html_init = r_init.text

    # Check trailing slot in initial state: submit visible, clear hidden
    assert 'id="btn-search-clear"' in html_init
    assert 'btn-search-clear hidden' in html_init
    assert 'id="btn-search-submit"' in html_init
    assert 'btn-search-submit' in html_init
    assert 'btn-search-submit hidden' not in html_init

    # Check category bar has all 6 chips
    assert 'class="search-category-bar"' in html_init
    assert 'data-category=""' in html_init
    assert 'data-category="cleanser"' in html_init
    assert 'data-category="toner"' in html_init
    assert 'data-category="ampoule"' in html_init
    assert 'data-category="lotion/cream"' in html_init
    assert 'data-category="suncare"' in html_init

    # 2. Test submitted search page with q
    r_q = guest_client.get('/search?purpose=explore&q=테스트')
    assert r_q.status_code == 200
    html_q = r_q.text

    # Check trailing slot in submitted state: clear visible, submit hidden
    assert 'btn-search-clear hidden' not in html_q
    assert 'btn-search-submit hidden' in html_q

    # Check that redundant '비교에 담기' is NOT in explore mode cards
    assert 'btn-compact-compare' not in html_q

    # 3. Test compare mode page with q (without and with base product)
    r_cmp = guest_client.get('/search?purpose=compare&q=테스트')
    assert r_cmp.status_code == 200
    html_cmp = r_cmp.text
    assert '기준으로 지정' in html_cmp

    r_cmp_with_base = guest_client.get('/search?purpose=compare&q=테스트&base_product_id=1')
    assert r_cmp_with_base.status_code == 200
    assert '비교에 담기' in r_cmp_with_base.text


def test_suncare_quick_chip_markup(guest_client):
    r = guest_client.get('/search?purpose=explore')
    assert r.status_code == 200
    # Option A: suncare category chip must not contain data-quick-query="선케어"
    assert 'data-quick-category="suncare"' in r.text
    assert 'data-quick-query="선케어"' not in r.text


def test_product_detail_back_url_safety(guest_client, db_session):
    from urllib.parse import quote
    from tests.features.analysis.test_flow import seed_products
    seed_products(db_session)

    # 1. Safe internal back_url is preserved
    safe_url = '/search?purpose=explore&category=suncare&page=2'
    r_safe = guest_client.get(f'/products/1?back_url={quote(safe_url)}')
    assert r_safe.status_code == 200
    assert '/search?purpose=explore' in r_safe.text
    assert 'category=suncare' in r_safe.text

    # 2. Open redirect attempts are rejected and fallback to /search?purpose=explore
    r_evil1 = guest_client.get('/products/1?back_url=https://evil.com')
    assert r_evil1.status_code == 200
    assert 'evil.com' not in r_evil1.text
    assert 'href="/search?purpose=explore"' in r_evil1.text

    r_evil2 = guest_client.get('/products/1?back_url=//evil.com/hack')
    assert r_evil2.status_code == 200
    assert 'evil.com' not in r_evil2.text
    assert 'href="/search?purpose=explore"' in r_evil2.text


def test_ingredient_synonym_search_and_collapse(guest_client, db_session):
    """성분 동의어 검색, 접기/펼치기 컨트롤, canonical 성분 필터링 단위/통합 테스트."""
    from sqlalchemy import text
    # 1. 외래키 제약조건에 맞는 source 및 성분, 제품 시드 등록
    with db_session() as session:
        session.execute(text("INSERT OR IGNORE INTO evidence_source (source_id, source_name, source_type) VALUES (4, '올리브영', 'retailer_page')"))
        session.execute(text("INSERT OR IGNORE INTO ingredient (ingredient_id, standard_name, english_name, aliases) VALUES (7, '나이아신아마이드', 'Niacinamide', '나이아신아마이드(비타민B3)')"))
        session.execute(text("INSERT OR IGNORE INTO ingredient (ingredient_id, standard_name, english_name, aliases) VALUES (1279, '나이아신', 'Niacin', NULL)"))
        session.execute(text("INSERT OR IGNORE INTO product (product_id, goods_no, product_name, brand, category, functional_check_status, source_id) VALUES (101, 'G101', '테스트 나이아신아마이드 세럼', '브랜드A', 'ampoule', 'registered', 4)"))
        session.execute(text("INSERT OR IGNORE INTO product (product_id, goods_no, product_name, brand, category, functional_check_status, source_id) VALUES (102, 'G102', '테스트 나이아신 크림', '브랜드B', 'lotion/cream', 'registered', 4)"))
        session.execute(text("INSERT OR IGNORE INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) VALUES (101, 1, '나이아신아마이드', 7, 'mapped')"))
        session.execute(text("INSERT OR IGNORE INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) VALUES (102, 1, '나이아신', 1279, 'mapped')"))
        session.commit()

    # 2. '나이아신' 검색 시 매칭 성분 및 이명 칩 노출
    res = guest_client.get('/search?purpose=explore&q=나이아신')
    assert res.status_code == 200
    html = res.text

    assert '성분 검색 결과' in html
    assert '나이아신아마이드' in html
    assert '니코틴아마이드' in html
    assert 'btn-toggle-ingredient-synonyms' in html
    assert '전성분 데이터 기준' in html

    # 3. Canonical ingredient 7 (나이아신아마이드) 선택 시 필터링
    res_7 = guest_client.get('/search?purpose=explore&q=나이아신&ingredient_id=7')
    assert res_7.status_code == 200
    html_7 = res_7.text
    assert '성분 필터 적용 중' in html_7
    assert '테스트 나이아신아마이드 세럼' in html_7
    assert '테스트 나이아신 크림' not in html_7

    # 4. Canonical ingredient 1279 (나이아신) 선택 시 필터링 - 나이아신아마이드와 나이아신은 분리됨
    res_1279 = guest_client.get('/search?purpose=explore&q=나이아신&ingredient_id=1279')
    assert res_1279.status_code == 200
    html_1279 = res_1279.text
    assert '성분 필터 적용 중' in html_1279
    assert '테스트 나이아신 크림' in html_1279
    assert '테스트 나이아신아마이드 세럼' not in html_1279



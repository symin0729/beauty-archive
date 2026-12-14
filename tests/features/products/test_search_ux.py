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



import re
import pytest
from fastapi.testclient import TestClient
from main import app

def test_search_navigation_from_home(guest_client):
    """홈 화면에서 검색 진입 시 뒤로가기 버튼이 /home으로 명시적으로 이동하는지 검증."""
    # 1. 홈 -> 검색 진입
    res = guest_client.get('/search?purpose=explore&focus=1&from=home')
    assert res.status_code == 200
    html = res.text
    # header-back 링크에 href="/home" 존재 및 data-history-back 부재 확인
    assert 'href="/home" class="header-back"' in html
    assert 'data-history-back' not in html

    # 2. 폼 내 hidden input으로 from=home 전달되는지 확인
    assert '<input type="hidden" name="from" value="home">' in html

    # 3. 홈 -> 검색 모드 전환(성분 모드 등) 시에도 from=home 유지
    res_ing = guest_client.get('/search?purpose=explore&mode=ingredient&from=home')
    assert res_ing.status_code == 200
    assert 'href="/home" class="header-back"' in res_ing.text

    # 4. 홈 -> 검색 실행(쿼리 입력 후 submit) 시에도 from=home 및 뒤로가기 유지
    res_q = guest_client.get('/search?purpose=explore&q=토너&from=home')
    assert res_q.status_code == 200
    assert 'href="/home" class="header-back"' in res_q.text


def test_search_navigation_from_explore(guest_client):
    """탐색 화면에서 검색 진입 시 뒤로가기 버튼이 /explore로 명시적으로 이동하는지 검증."""
    res = guest_client.get('/search?purpose=explore&focus=1&from=explore')
    assert res.status_code == 200
    assert 'href="/explore" class="header-back"' in res.text
    assert 'data-history-back' not in res.text


def test_search_navigation_direct_open_fallback(guest_client):
    """from 파라미터 없이 직접 검색 페이지 접근 또는 새로고침 시 안전한 인앱 경로(/home)로 fallback되는지 검증."""
    # 1. 탐색 검색 모드 기본 fallback -> /home
    res = guest_client.get('/search?purpose=explore')
    assert res.status_code == 200
    assert 'href="/home" class="header-back"' in res.text
    assert 'data-history-back' not in res.text

    # 2. 비교 검색 모드 fallback -> /analysis
    res_cmp = guest_client.get('/search?purpose=compare')
    assert res_cmp.status_code == 200
    assert 'href="/analysis" class="header-back"' in res_cmp.text
    assert 'data-history-back' not in res_cmp.text


def test_home_page_search_links_contain_from_home(guest_client):
    """홈 화면의 검색 진입점들이 from=home 파라미터를 포함하고 있는지 검증."""
    res = guest_client.get('/home')
    assert res.status_code == 200
    html = res.text

    # 검색바 진입 링크
    assert 'href="/search?purpose=explore&amp;focus=1&amp;from=home"' in html or 'href="/search?purpose=explore&focus=1&from=home"' in html

    # 검색 모드 토글 (제품 / 성분)
    assert 'href="/search?purpose=explore&amp;focus=1&amp;mode=product&amp;from=home"' in html or 'href="/search?purpose=explore&focus=1&mode=product&from=home"' in html
    assert 'href="/search?purpose=explore&amp;focus=1&amp;mode=ingredient&amp;from=home"' in html or 'href="/search?purpose=explore&focus=1&mode=ingredient&from=home"' in html


def test_explore_page_search_links_contain_from_explore(guest_client):
    """탐색 화면의 검색 진입점들이 from=explore 파라미터를 포함하고 있는지 검증."""
    res = guest_client.get('/explore')
    assert res.status_code == 200
    html = res.text
    assert 'from=explore' in html


def test_product_detail_back_navigation(guest_client, db_session):
    """제품 상세 화면의 back_url / from 파라미터 처리 및 안전한 fallback 검증."""
    from tests.features.analysis.test_flow import seed_products
    seed_products(db_session)

    # 1. 홈에서 진입 시
    res_home = guest_client.get('/products/1?back_url=/home&from=home')
    assert res_home.status_code == 200
    assert 'href="/home" class="header-back"' in res_home.text

    # 2. 화장대에서 진입 시
    res_vanity = guest_client.get('/products/1?from=vanity')
    assert res_vanity.status_code == 200
    assert 'href="/vanity" class="header-back"' in res_vanity.text

    # 3. 성분 상세 화면에서 진입 시
    res_ing = guest_client.get('/products/1?back_url=/ingredients/3')
    assert res_ing.status_code == 200
    assert 'href="/ingredients/3" class="header-back"' in res_ing.text

    # 4. 악의적인 외부 URL 인젝션 시 안전한 기본 경로(/search?purpose=explore)로 fallback
    res_evil = guest_client.get('/products/1?back_url=https://evil.com')
    assert res_evil.status_code == 200
    assert 'https://evil.com' not in res_evil.text
    assert 'href="/search?purpose=explore" class="header-back"' in res_evil.text


def test_ingredient_detail_back_navigation(guest_client, db_session):
    """성분 상세 화면의 back_url / from 파라미터 처리 검증."""
    from tests.features.analysis.test_flow import seed_products
    seed_products(db_session)

    # 1. 분석 결과에서 진입 시 분석 결과로 복귀
    res_analysis = guest_client.get('/ingredients/1?from=analysis&back_url=/analysis/5')
    assert res_analysis.status_code == 200
    assert 'href="/analysis/5" class="header-back"' in res_analysis.text

    # 2. 홈에서 진입 시
    res_home = guest_client.get('/ingredients/1?from=home')
    assert res_home.status_code == 200
    assert 'href="/home" class="header-back"' in res_home.text

    # 3. 기본 진입 시 성분 사전(/ingredients)으로 이동
    res_default = guest_client.get('/ingredients/1')
    assert res_default.status_code == 200
    assert 'href="/ingredients" class="header-back"' in res_default.text


def test_privacy_page_back_navigation(guest_client):
    """개인정보 처리방침 화면의 뒤로가기 링크 및 fallback 검증."""
    # 1. 마이페이지(/me)에서 진입 시
    res_me = guest_client.get('/privacy?from=me&back_url=/me')
    assert res_me.status_code == 200
    assert 'href="/me" class="header-back"' in res_me.text
    assert 'href="/me" class="btn btn-secondary"' in res_me.text
    assert 'history.back()' not in res_me.text

    # 2. 시작/웰컴 화면에서 진입 시
    res_start = guest_client.get('/privacy?from=start&back_url=/start')
    assert res_start.status_code == 200
    assert 'href="/start" class="header-back"' in res_start.text

    # 3. 프로필 수정 화면에서 진입 시
    res_profile = guest_client.get('/privacy?from=profile&back_url=/profile')
    assert res_profile.status_code == 200
    assert 'href="/profile" class="header-back"' in res_profile.text

    # 4. 직접 접근 시 안전한 기본값(/me)으로 fallback
    res_default = guest_client.get('/privacy')
    assert res_default.status_code == 200
    assert 'href="/me" class="header-back"' in res_default.text


def test_analysis_history_back_navigation(member_client, db_session):
    """분석 및 비교 결과 화면에서 from=history 시 /history로 복귀하는지 검증."""
    from tests.features.analysis.test_flow import seed_products
    seed_products(db_session)
    for pid in (1, 2):
        member_client.post("/vanity/add", data={"product_id": pid})
        member_client.post("/routines/main/add", data={"product_id": pid})

    res_analysis = member_client.post("/analysis/routine", data={"routine_type": "main"}, follow_redirects=False)
    analysis_id = int(res_analysis.headers["location"].split("/")[-1])

    res_compare = member_client.post("/compare", data={"base_product_id": 1, "product_ids": 2}, follow_redirects=False)
    comparison_id = int(res_compare.headers["location"].split("/")[-1])

    res_analysis_get = member_client.get(f'/analysis/{analysis_id}?from=history')
    assert res_analysis_get.status_code == 200
    assert 'href="/history" class="header-back"' in res_analysis_get.text

    res_compare_get = member_client.get(f'/compare/{comparison_id}?from=history')
    assert res_compare_get.status_code == 200
    assert 'href="/history" class="header-back"' in res_compare_get.text


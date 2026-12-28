from fastapi.testclient import TestClient
from main import app

def test_search_ux_elements(guest_client, db_session):
    from tests.features.analysis.test_flow import seed_products
    seed_products(db_session)

    # 1. Test initial search page (dedicated search, no explore feed)
    r_init = guest_client.get('/search?purpose=explore')
    assert r_init.status_code == 200
    html_init = r_init.text

    # Check search submit button and trailing clear button
    assert 'id="btn-search-clear"' in html_init
    assert 'btn-search-clear hidden' in html_init
    assert 'id="btn-search-submit"' in html_init

    # Category chips are removed from the product search screen
    assert 'class="search-category-bar"' not in html_init
    assert 'data-quick-category=' not in html_init

    # Search page has popular search rankings and recent searches, NOT explore archive/feed
    assert '최근 검색어' in html_init
    assert 'id="recent-search-chips"' in html_init
    assert 'id="btn-clear-all-recent"' in html_init
    assert '인기 제품' in html_init
    assert '성분 아카이브' not in html_init
    assert '제품 둘러보기' not in html_init

    # 1-1. Test explore page independently has archive and browse grid
    r_explore = guest_client.get('/explore')
    assert r_explore.status_code == 200
    assert '성분 아카이브' in r_explore.text
    assert '제품 둘러보기' in r_explore.text

    # 2. Test submitted search page with q
    r_q = guest_client.get('/search?purpose=explore&q=테스트')
    assert r_q.status_code == 200
    html_q = r_q.text

    # Clear button visible when query present
    assert 'btn-search-clear hidden' not in html_q

    # Check that redundant '비교에 담기' is NOT in explore mode cards
    assert 'btn-compact-compare' not in html_q

    # 3. Test compare mode page with q (without and with base product)
    r_cmp = guest_client.get('/search?purpose=compare&q=테스트')
    assert r_cmp.status_code == 200
    html_cmp = r_cmp.text
    assert '+ 비교에 담기' in html_cmp

    r_cmp_with_base = guest_client.get('/search?purpose=compare&q=테스트&base_product_id=1')
    assert r_cmp_with_base.status_code == 200
    assert '비교에 담기' in r_cmp_with_base.text


def test_suncare_quick_chip_markup(guest_client):
    r = guest_client.get('/search?purpose=explore')
    assert r.status_code == 200
    assert 'class="search-category-bar"' not in r.text
    assert 'data-category="suncare"' not in r.text


def test_popular_products_and_ingredients_interactions(guest_client, db_session):
    """인기 제품 및 인기 성분 클릭 인터랙션, 쿼리 보존, 전성분 매칭, 상세 직행 방지 테스트."""
    from sqlalchemy import text

    # Seed test data in test db
    with db_session() as session:
        session.execute(text("INSERT OR IGNORE INTO evidence_source (source_id, source_name, source_type) VALUES (4, '올리브영', 'retailer_page')"))
        session.execute(text("INSERT OR IGNORE INTO ingredient (ingredient_id, standard_name, english_name, aliases) VALUES (7, '나이아신아마이드', 'Niacinamide', '나이아신아마이드(비타민B3)')"))
        session.execute(text("INSERT OR IGNORE INTO product (product_id, goods_no, product_name, brand, category, functional_check_status, source_id) VALUES (201, 'G201', '구달 청귤 비타C 잡티케어 세럼', '구달', 'ampoule', 'registered', 4)"))
        session.execute(text("INSERT OR IGNORE INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) VALUES (201, 1, '나이아신아마이드', 7, 'mapped')"))
        session.commit()

    # 1. 초기 explore 페이지에 성분 아카이브 및 제품 둘러보기 노출 (독립된 /explore 라우트)
    r_explore = guest_client.get('/explore')
    assert r_explore.status_code == 200
    assert 'explore-archive' in r_explore.text
    assert 'explore-browse-grid' in r_explore.text
    assert 'href="/ingredients"' in r_explore.text

    # 전용 검색 화면 (/search?purpose=explore)에는 탐색 피드가 없고 인기 검색어 2열 그리드 노출
    r_search = guest_client.get('/search?purpose=explore')
    assert r_search.status_code == 200
    assert 'explore-archive' not in r_search.text
    assert 'popular-products-grid' in r_search.text

    # 과거 순위 변동 근거 없는 상승 트렌드 화살표가 제거되었는지 검증
    assert 'rank-trend-up' not in r_search.text

    # 2. 인기 제품 클릭 시: 제품 상세로 직행하지 않고 해당 제품명을 쿼리로 검색 결과 페이지 이동
    r_prod = guest_client.get('/search?purpose=explore&q=구달 청귤 비타C 세럼')
    assert r_prod.status_code == 200
    assert '검색 결과' in r_prod.text
    assert '구달' in r_prod.text

    # 3. 인기 성분 클릭 시: 성분 상세로 직행하지 않고 해당 성분을 포함한 제품 검색 결과 페이지 이동
    r_ing = guest_client.get('/search?purpose=explore&q=나이아신아마이드')
    assert r_ing.status_code == 200
    assert '검색 결과' in r_ing.text
    assert '성분 검색 결과' in r_ing.text
    # 성분 정보 명시적 요청 시를 위한 성분 아카이브 상세 페이지 이동 경로 제공
    assert 'link-ingredient-archive-detail' in r_ing.text
    assert 'href="/ingredients/' in r_ing.text


def test_all_10_popular_ingredients_match_registered_products(tmp_path):
    """실제 등록 전성분 DB(data/seed) 기준으로 10대 인기 성분 매칭 및 등록 제품 조회 검증."""
    import importlib.util
    from pathlib import Path
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from backend.features.ingredients.service import matching_ingredient_ids
    from backend.features.products.service import explore_products

    root = Path(__file__).resolve().parents[3]
    spec = importlib.util.spec_from_file_location("build_db", root / "data" / "scripts" / "build_db.py")
    build_db = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build_db)

    db_path = tmp_path / "seed_test.db"
    build_db.build(db_path)
    engine = create_engine(f"sqlite:///{db_path}")
    Session = sessionmaker(bind=engine)
    db = Session()
    try:
        popular_ingredients = [
            '나이아신아마이드', '판테놀', '센텔라아시아티카', '스쿠알란', '세라마이드NP',
            '아데노신', '히알루론산', '자작나무수액', '비타민C', '베타글루칸'
        ]
        for ing in popular_ingredients:
            ids = matching_ingredient_ids(db, ing, 5)
            assert len(ids) > 0, f"성분 '{ing}'은(는) 등록된 성분 ID와 매칭되어야 합니다."
            res = explore_products(db, ing, ids, page=1, size=5)
            assert res['total'] > 0, f"성분 '{ing}'은(는) 전성분에 포함된 등록 제품을 반환해야 합니다 (반환: {res['total']}개)."
    finally:
        db.close()
        engine.dispose()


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


def test_unified_search_page_layout(guest_client):
    """통합 검색 페이지 모바일 레이아웃 및 5대 핵심 요구사항 검증.
    1. 헤더: 좌측 뒤로 가기, 중앙 '검색' 타이틀, 우측 홈 아이콘
    2. 검색 모드: 하나의 세그먼트 컨트롤 안에 '제품·브랜드 검색'과 '성분 검색'
    3. 검색 입력창: 세그먼트 컨트롤 바로 아래, 컴팩트 높이, 둥근 테두리, 검색 아이콘
    4. 본문 간격: 검색창과 후속 섹션 사이의 일관된 간격 유지
    5. 하단 내비게이션: 기존 5개 탭 규격 보존
    """
    res = guest_client.get('/search?purpose=explore')
    assert res.status_code == 200
    html = res.text

    # 1. 헤더 검증
    assert 'class="header-back"' in html
    assert 'class="header-home"' in html
    assert 'href="/home"' in html
    assert '<h1 class="header-title">검색</h1>' in html

    # 2. 검색 모드 세그먼트 컨트롤 검증
    assert 'class="search-mode-segmented-control"' in html
    assert 'id="tab-mode-product"' in html
    assert '제품·브랜드 검색' in html
    assert 'id="tab-mode-ingredient"' in html
    assert '성분 검색' in html

    # 3. 컴팩트 검색 입력창 검증
    assert 'class="integrated-search-field"' in html
    assert 'id="btn-search-submit"' in html
    assert 'id="product-query"' in html
    assert 'placeholder="제품·브랜드 또는 성분 검색"' in html

    # 3-1. 최근 검색어 및 인기 검색 섹션 검증
    assert 'class="recent-searches-section"' in html
    assert 'id="recent-search-chips"' in html
    assert 'id="btn-clear-all-recent"' in html
    assert '최근 검색어' in html
    assert '지우기' in html
    assert 'id="popular-search-section"' in html
    assert 'id="popular-products-grid"' in html

    # 4. 불필요한 카드/과대 컨테이너 검증
    assert 'class="search-view-container card"' not in html

    # 5. 하단 내비게이션 5개 탭 유지 검증
    assert 'class="bottom-tab' in html
    assert 'href="/home"' in html
    assert 'href="/explore"' in html
    assert 'href="/vanity"' in html
    assert 'href="/analysis"' in html
    assert 'href="/diary"' in html


def test_sticky_filter_chip_bar_visibility_and_integration(guest_client):
    """올리브영 스타일 1줄 sticky 필터·정렬 칩 바 노출 조건 및 중복 방지 검증.
    - '검색' 초기 화면(/search?purpose=explore)에서는 칩 바 숨김(미노출).
    - '검색결과' 화면(/search?purpose=explore&q=세럼)에서는 칩 바 노출.
    - 기존 explore-category-tabs 중복 제거 확인.
    - 검색어(q)와 카테고리·정렬·기능성·알레르기 안심 조건이 AND로 유지되는지 확인.
    """
    # 1. 초기 검색 화면: 칩 바 미노출
    res_initial = guest_client.get('/search?purpose=explore')
    assert res_initial.status_code == 200
    assert 'id="sticky-filter-bar"' not in res_initial.text
    assert 'explore-category-tabs' not in res_initial.text

    # 2. 검색결과 화면: 1줄 sticky 칩 바 노출 및 기존 카테고리 탭 중복 없음
    res_results = guest_client.get('/search?purpose=explore&q=세럼')
    assert res_results.status_code == 200
    html = res_results.text
    assert 'id="sticky-filter-bar"' in html
    assert 'class="sticky-filter-bar"' in html
    assert 'explore-category-tabs' not in html

    # 3. 칩 구성 검증 (정렬, 카테고리 5종, 기능성 3종, 알레르기 안심 1종)
    assert 'id="btn-sort-sheet-trigger"' in html
    assert '기본순' in html
    assert '토너' in html
    assert '세럼·앰플' in html
    assert '크림' in html
    assert '선케어' in html
    assert '클렌징' in html
    assert '미백' in html
    assert '주름개선' in html
    assert '자외선차단' in html
    assert '알레르기 표기 없음' in html
    assert '알레르기 안심' not in html

    # 4. AND 조건 유지: 칩 링크에 q=세럼이 포함되어 있는지 검증
    assert 'q=%EC%84%B8%EB%9F%BC' in html or 'q=세럼' in html
    assert 'category=toner' in html
    assert 'category=ampoule' in html
    assert 'functional=FT01' in html
    assert 'allergen_free=1' in html


def test_explore_page_sticky_filter_chip_bar(guest_client):
    """탐색 기본 화면(/explore) 1줄 sticky 칩 바 노출 검증."""
    res = guest_client.get('/explore')
    assert res.status_code == 200
    html = res.text
    assert 'id="explore-sticky-filter-bar"' in html
    assert 'class="sticky-filter-bar"' in html
    assert 'id="btn-explore-sort-trigger"' in html
    assert 'data-explore-category=""' in html
    assert 'data-explore-category="toner"' in html
    assert 'data-explore-category="ampoule"' in html
    assert 'data-explore-functional="FT01"' in html
    assert 'data-explore-allergen-free="1"' in html
    assert 'id="explore-sort-sheet-overlay"' in html


def test_search_filter_and_empty_state_reset(guest_client):
    """검색 결과 필터 적용 및 0건일 때 빈 상태 안내 + [필터 초기화] 버튼 검증."""
    # 1. 활성 필터 적용 시 칩 하이라이트 검증
    res_filtered = guest_client.get('/search?purpose=explore&q=세럼&category=ampoule&sort=price_asc&functional=FT01&allergen_free=1')
    assert res_filtered.status_code == 200
    html_filtered = res_filtered.text
    assert 'class="sticky-chip sticky-chip-sort active"' in html_filtered
    assert '가격 낮은순' in html_filtered
    assert 'class="sticky-chip active"' in html_filtered  # ampoule category active

    # 2. 결과가 0건인 조합 시 빈 상태 및 제품 등록 요청 CTA 버튼 검증 (Screen 1 스펙)
    res_empty = guest_client.get('/search?purpose=explore&q=존재하지않는화장품검색어xyz999')
    assert res_empty.status_code == 200
    html_empty = res_empty.text
    assert '찾으시는 제품이 없나요?' in html_empty
    assert '다른 검색어나 카테고리를 확인해 보세요.' in html_empty
    assert '+ 제품 등록 요청하기' in html_empty
    assert '/products/request' in html_empty
    assert 'search-empty.png' in html_empty
    assert '찾으시는 제품이 없나요? 제품 등록을 요청해 보세요!' in html_empty


def test_api_products_sorting_and_filtering(guest_client, db_session):
    """/api/products API에서 sort, functional, allergen_free 쿼리 파라미터 작동 검증."""
    from sqlalchemy import text
    with db_session() as db:
        db.execute(text("INSERT INTO evidence_source (source_id, source_name, source_type) VALUES (1, '식약처 고시', 'mfds_notice')"))
        db.execute(text("""
            INSERT INTO product (product_id, goods_no, product_name, brand, category, price, verification_status, functional_check_status, product_version)
            VALUES 
            (101, 'g101', '비타민C 세럼', '이니스프리', 'ampoule', 15000, 'verified', 'registered', 'v1'),
            (102, 'g102', '수분 크림', '닥터지', 'lotion/cream', 32000, 'verified', 'registered', 'v1'),
            (103, 'g103', '진정 토너', '라운드랩', 'toner', 8000, 'verified', 'registered', 'v1')
        """))
        db.execute(text("""
            INSERT INTO functional_cosmetics_claim (
                product_id, functional_category_id, api_efficacy_text, is_estimated,
                mapping_status, verification_status, taxonomy_version
            ) VALUES (
                101, 'FT01', '미백에 도움을 줍니다.', 0, 'mapped', 'verified', '1.0'
            )
        """))
        db.execute(text("INSERT INTO allergen (allergen_id, allergen_name, match_names, source_id) VALUES (1, '리모넨', '리모넨', 1)"))
        db.execute(text("INSERT INTO product_allergen (product_id, allergen_id, raw_ingredient_name) VALUES (102, 1, '리모넨')"))
        db.commit()

    # 1. 정렬: 가격 낮은순
    res_asc = guest_client.get('/api/products?size=10&sort=price_asc')
    assert res_asc.status_code == 200
    items_asc = res_asc.json().get('items', [])
    prices = [p['price'] for p in items_asc if p.get('price') is not None]
    assert len(prices) >= 2
    assert prices == sorted(prices)

    # 2. 정렬: 가격 높은순
    res_desc = guest_client.get('/api/products?size=10&sort=price_desc')
    assert res_desc.status_code == 200
    items_desc = res_desc.json().get('items', [])
    prices_desc = [p['price'] for p in items_desc if p.get('price') is not None]
    assert len(prices_desc) >= 2
    assert prices_desc == sorted(prices_desc, reverse=True)

    # 3. 기능성 필터 (FT01: 미백)
    res_func = guest_client.get('/api/products?size=10&functional=FT01')
    assert res_func.status_code == 200
    items_func = res_func.json().get('items', [])
    assert len(items_func) == 1
    assert items_func[0]['product_id'] == 101

    # 4. 알레르기 유발 성분 배제 필터
    res_allergen = guest_client.get('/api/products?size=10&allergen_free=1')
    assert res_allergen.status_code == 200
    items_allergen = res_allergen.json().get('items', [])
    assert len(items_allergen) == 2
    assert {p['product_id'] for p in items_allergen} == {101, 103}


def test_search_whitespace_normalization(guest_client, db_session):
    """BA-UT-01: 띄어쓰기 차이나 연속 공백, 붙여쓰기 검색어 정규화 동작 검증."""
    from sqlalchemy import text
    with db_session() as db:
        db.execute(text("INSERT OR IGNORE INTO evidence_source (source_id, source_name, source_type) VALUES (1, '식약처', 'mfds_notice')"))
        db.execute(text("""
            INSERT OR REPLACE INTO product (product_id, goods_no, product_name, clean_name, brand, category, price, verification_status, functional_check_status, source_id)
            VALUES 
            (501, 'g501', '어성초 77 수딩 토너', '어성초 77 수딩 토너', '아누아', 'toner', 18000, 'verified', 'registered', 1),
            (502, 'g502', '올리고 히알루론산 5000 토너', '올리고 히알루론산 5000 토너', '더랩바이블랑두', 'toner', 21000, 'verified', 'registered', 1)
        """))
        db.commit()

    # 1. 붙여쓰기 검색: '아누아어성초' -> '아누아' + '어성초 77 수딩 토너' 매칭 성공
    res1 = guest_client.get('/api/products?q=아누아어성초')
    assert res1.status_code == 200
    items1 = res1.json().get('items', [])
    assert len(items1) >= 1
    assert items1[0]['product_id'] == 501

    # 2. 제품명 내부 띄어쓰기 생략 검색: '어성초77토너' 또는 '어성초 77 토너' -> '어성초 77 수딩 토너'
    # '어성초'와 '토너' 2단어 검색
    res2 = guest_client.get('/api/products?q=어성초 토너')
    assert res2.status_code == 200
    items2 = res2.json().get('items', [])
    assert any(p['product_id'] == 501 for p in items2)

    # 2-1. 제품명 붙여쓰기 검색: '어성초77수딩토너' -> '어성초 77 수딩 토너' 매칭 성공
    res2_1 = guest_client.get('/api/products?q=어성초77수딩토너')
    assert res2_1.status_code == 200
    items2_1 = res2_1.json().get('items', [])
    assert any(p['product_id'] == 501 for p in items2_1)

    # 3. 앞뒤 및 다중 공백 포함 검색: '  더랩   바이블랑두   히알루론산  '
    res3 = guest_client.get('/api/products?q=  더랩   바이블랑두   히알루론산  ')
    assert res3.status_code == 200
    items3 = res3.json().get('items', [])
    assert len(items3) >= 1
    assert items3[0]['product_id'] == 502

    # 4. HTML 검색 페이지(/search?purpose=explore)에서도 붙여쓴 키워드로 검색 결과 노출
    res_html = guest_client.get('/search?purpose=explore&q=아누아어성초')
    assert res_html.status_code == 200
    assert '어성초 77 수딩 토너' in res_html.text






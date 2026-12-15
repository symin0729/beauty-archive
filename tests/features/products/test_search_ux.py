from fastapi.testclient import TestClient
from main import app

def test_search_ux_elements(guest_client, db_session):
    from tests.features.analysis.test_flow import seed_products
    seed_products(db_session)

    # 1. Test initial explore search page
    r_init = guest_client.get('/search?purpose=explore')
    assert r_init.status_code == 200
    html_init = r_init.text

    # Check leading search icon / submit button and trailing clear button
    assert 'id="btn-search-clear"' in html_init
    assert 'btn-search-clear hidden' in html_init
    assert 'id="btn-search-submit"' in html_init
    assert 'btn-search-leading' in html_init

    # Check category bar has all 6 chips
    assert 'class="search-category-bar"' in html_init
    assert 'data-category=""' in html_init
    assert 'data-category="cleanser"' in html_init
    assert 'data-category="toner"' in html_init
    assert 'data-category="ampoule"' in html_init
    assert 'data-category="lotion/cream"' in html_init
    assert 'data-category="suncare"' in html_init

    # Check two-column popular rankings layout
    assert '인기 성분' in html_init
    assert '인기 제품' in html_init
    assert 'data-popular-ingredient="나이아신아마이드"' in html_init
    assert 'data-popular-product="구달 청귤 비타C 세럼"' in html_init
    assert '최근 검색어' in html_init
    assert 'btn-clear-all-recent' in html_init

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
    assert '기준으로 지정' in html_cmp

    r_cmp_with_base = guest_client.get('/search?purpose=compare&q=테스트&base_product_id=1')
    assert r_cmp_with_base.status_code == 200
    assert '비교에 담기' in r_cmp_with_base.text


def test_suncare_quick_chip_markup(guest_client):
    r = guest_client.get('/search?purpose=explore')
    assert r.status_code == 200
    # Suncare category chip must be present in category bar
    assert 'data-category="suncare"' in r.text
    assert 'data-quick-query="선케어"' not in r.text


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

    # 1. 초기 explore 페이지에 인기 성분 및 인기 제품 버튼 노출
    r_init = guest_client.get('/search?purpose=explore')
    assert r_init.status_code == 200

    popular_ingredients = [
        '나이아신아마이드', '판테놀', '센텔라아시아티카', '스쿠알란', '세라마이드NP',
        '아데노신', '히알루론산', '자작나무수액', '비타민C', '베타글루칸'
    ]
    for ing in popular_ingredients:
        assert f'data-popular-ingredient="{ing}"' in r_init.text
        # 초기 화면의 인기 성분 목록은 상세 페이지로 직행하지 않음
        assert f'href="/ingredients/{ing}"' not in r_init.text

    popular_products = [
        '구달 청귤 비타C 세럼', '라운드랩 자작나무 선크림', '에스네이처 스쿠알란 크림',
        '네오젠 나이아신 15 세럼', '아누아 피치 70 세럼', '달바 비타 캡슐 세럼',
        '토리든 다이브인 세럼', '스킨1004 센텔라 앰플', '이니스프리 비타C 세럼', '메디힐 수분흔적 세럼'
    ]
    for prod in popular_products:
        assert f'data-popular-product="{prod}"' in r_init.text

    # 과거 순위 변동 근거 없는 상승 트렌드 화살표가 제거되었는지 검증
    assert 'rank-trend-up' not in r_init.text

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



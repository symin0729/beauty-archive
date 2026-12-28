"""카테고리 탐색 화면(S-00-CAT) 및 헤더 ≡ 메뉴 테스트."""

import pytest
from sqlalchemy import text


@pytest.fixture
def products(db_session):
    """테스트용 가짜 제품 데이터."""
    with db_session() as db:
        db.execute(text(
            "INSERT INTO evidence_source (source_id, source_name, source_url, source_type, accessed_at) VALUES "
            "(1, '식약처 API', NULL, 'mfds_api', '2026-12-08'), "
            "(4, '올리브영', 'https://www.oliveyoung.co.kr', 'retailer_page', NULL)"
        ))
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, ingredients_raw, "
            "functional_check_status, functional_checked_at, verification_status, source_id, product_version) VALUES "
            "(1, 'G1', '독도 클렌저', '라운드랩', 'cleanser', '정제수', 'registered', '2026-12-08', 'verified', 4, '2026-12-10'), "
            "(2, 'G2', '독도 토너', '라운드랩', 'toner', '정제수', 'registered', '2026-12-08', 'verified', 4, '2026-12-10'), "
            "(3, 'G3', '어성초 앰플', '아누아', 'ampoule', '정제수', 'registered', '2026-12-08', 'verified', 4, '2026-12-10'), "
            "(4, 'G4', '수분 크림', '닥터지', 'lotion/cream', '정제수', 'registered', '2026-12-08', 'verified', 4, '2026-12-10'), "
            "(5, 'G5', '선크림', '라운드랩', 'suncare', '정제수', 'registered', '2026-12-08', 'verified', 4, '2026-12-10')"
        ))
        db.execute(text("INSERT INTO ingredient (ingredient_id, standard_name) VALUES (1, '정제수'), (2, '나이아신아마이드')"))
        db.execute(text(
            "INSERT INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) VALUES "
            "(1, 1, '정제수', 1, 'mapped'), (2, 1, '정제수', 1, 'mapped'), (3, 1, '정제수', 1, 'mapped'), (4, 1, '정제수', 1, 'mapped'), (5, 1, '정제수', 1, 'mapped')"
        ))
        db.commit()


def test_home_and_explore_header_menu_button(guest_client, products):
    """홈 및 탐색 탭 헤더에 ≡(카테고리 탐색) 메뉴 링크가 존재해야 함."""
    resp_home = guest_client.get("/home")
    assert resp_home.status_code == 200
    assert 'class="header-menu-btn"' in resp_home.text
    assert 'href="/categories"' in resp_home.text

    resp_explore = guest_client.get("/explore")
    assert resp_explore.status_code == 200
    assert 'class="header-menu-btn"' in resp_explore.text
    assert 'href="/categories"' in resp_explore.text


def test_categories_page_status_and_tabs(guest_client, products):
    """/categories 및 /explore/categories 접속 및 서브탭 확인."""
    for path in ("/categories", "/explore/categories"):
        resp = guest_client.get(path)
        assert resp.status_code == 200
        assert "카테고리 탐색" in resp.text
        assert "카테고리" in resp.text
        assert "브랜드" in resp.text
        assert "성분별" in resp.text
        assert "저장" in resp.text
        assert "최근 본" in resp.text


def test_categories_page_actual_db_categories(guest_client, products):
    """실제 DB 카테고리(스킨케어, 클렌징, 선케어 및 세부 카테고리) 매핑 확인."""
    resp = guest_client.get("/categories")
    assert resp.status_code == 200

    # 대분류
    assert "스킨케어" in resp.text
    assert "클렌징" in resp.text
    assert "선케어" in resp.text
    assert "전체 보기" in resp.text

    # 세부분류 및 탐색 필터 URL
    assert "/explore?category=skincare" in resp.text
    assert "/explore?category=toner" in resp.text
    assert "/explore?category=ampoule" in resp.text
    assert "/explore?category=lotion/cream" in resp.text
    assert "/explore?category=cleanser" in resp.text
    assert "/explore?category=suncare" in resp.text


def test_categories_page_brands_and_ingredients(guest_client, products):
    """브랜드 탭 및 성분별 탭의 실제 DB 데이터 및 검색 필터 연동 확인."""
    resp = guest_client.get("/categories?tab=brand")
    assert resp.status_code == 200
    assert "인기 브랜드" in resp.text
    assert "라운드랩" in resp.text

    resp_ing = guest_client.get("/categories?tab=ingredient")
    assert resp_ing.status_code == 200
    assert "주요 성분 아카이브" in resp_ing.text
    assert "정제수" in resp_ing.text


def test_categories_page_vanity_owned_badge(member_client, products):
    """내 화장대에 제품이 있을 때 대분류 헤더에 '내 화장대 N개' 배지가 표시되고 세부분류 행에는 중복 표시되지 않는지 확인."""
    # 1. 화장대에 토너(product_id=2) 추가
    add_resp = member_client.post("/api/vanity", json={"product_id": 2})
    assert add_resp.status_code in (200, 201)

    # 2. 카테고리 페이지 확인
    resp = member_client.get("/categories")
    assert resp.status_code == 200
    # 스킨케어 대분류 헤더에 '내 화장대 1개' 및 필터 링크 연결 확인
    assert 'data-owned-group="skincare"' in resp.text
    assert 'href="/vanity?tab=owned&amp;category=skincare"' in resp.text
    # 세부분류 행에는 중복 보유 배지가 없어야 함
    assert "data-owned-code" not in resp.text
    assert "미보유" not in resp.text


def test_categories_page_selected_category_highlight(guest_client, products):
    """특정 카테고리 파라미터 전달 시 선택 상태 강조(is-selected) 확인."""
    resp = guest_client.get("/categories?category=toner")
    assert resp.status_code == 200
    assert 'subcategory-link is-selected' in resp.text
    assert 'data-category-code="toner"' in resp.text


def test_explore_and_vanity_skincare_category(member_client, products):
    """스킨케어 전체 탐색(/explore?category=skincare) 및 내 화장대 대분류 필터링 연동 확인."""
    # 1. 탐색 페이지에서 skincare 카테고리 로드 정상
    resp_explore = member_client.get("/explore?category=skincare")
    assert resp_explore.status_code == 200

    # 2. 화장대에 토너 등록 후 vanity owned 페이지 접속
    member_client.post("/api/vanity", json={"product_id": 2})
    resp_vanity = member_client.get("/vanity?tab=owned&category=skincare")
    assert resp_vanity.status_code == 200
    assert "독도 토너" in resp_vanity.text


def test_categories_recent_viewed_tab_elements(guest_client, products):
    """최근 본 탭 컨테이너, 빈 상태 안내 및 제품 상세 페이지의 최근 본 기록 스크립트 확인."""
    # 1. 최근 본 탭 확인
    resp = guest_client.get("/categories?tab=recent")
    assert resp.status_code == 200
    assert "recent-products-grid" in resp.text
    assert "recent-products-header" in resp.text
    assert "최근 본 제품이 없어요" in resp.text
    assert "제품 둘러보기" in resp.text
    assert "recent_viewed_products" in resp.text

    # 2. 제품 상세 페이지(GET /products/1)에 최근 본 저장 스크립트 포함 확인
    resp_detail = guest_client.get("/products/1")
    assert resp_detail.status_code == 200
    assert "saveRecentViewedProduct" in resp_detail.text
    assert "recent_viewed_products" in resp_detail.text



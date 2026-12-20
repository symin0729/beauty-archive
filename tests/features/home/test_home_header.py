"""S-00-H 홈 화면 최신 헤더 및 통합 검색창 검증 테스트.

1. 헤더 구성:
   - 좌측: 햄버거 메뉴 아이콘(☰, /me 연결)
   - 중앙: 독립 중앙 배치 로고 (심볼 + 워드마크)
   - 우측: 별도 아이콘 없음 (스페이서)
2. 통합 검색창 구성:
   - 좌측: 브랜드 블루(#356AE6) 돋보기 아이콘
   - 플레이스홀더: "제품명, 브랜드, 성분을 검색해 보세요"
   - GET /search?purpose=explore 연동
3. 기존 하단 4개 탭 및 비홈 화면 헤더 무결성 유지
"""
from fastapi.testclient import TestClient


def test_home_header_layout(guest_client):
    """홈 화면 헤더의 좌측 햄버거, 중앙 로고, 우측 여백 스페이서 및 검색창 마크업 검증."""
    response = guest_client.get("/home")
    assert response.status_code == 200
    html = response.text

    # 1. 홈 전용 상단 헤더 확인
    assert "brand-strip-home" in html

    # 2. 좌측 햄버거 메뉴는 마이 아카이브 탭과 중복되어 홈 헤더에서 제거됨
    assert 'class="home-hamburger-btn"' not in html

    # 3. 중앙 로고: 심볼 + 워드마크 (실제 텍스트 워드마크 또는 SVG 워드마크 지원)
    assert 'class="brand-logo-link"' in html
    assert 'href="/home"' in html
    assert '/static/img/brand/symbol/beauty-archive_symbol.svg' in html
    assert ('class="brand-wordmark-text"' in html or '/static/img/brand/logo/beauty-archive_wordmark.svg' in html)
    if 'class="brand-wordmark-text"' in html:
        assert 'char-pink">B</span>' in html
        assert 'char-blue">A</span>' in html

    # 4. 홈 헤더 우측 상단 작은 🔍 아이콘 확인 (누르면 /search?purpose=explore&autofocus=1 로 이동)
    assert 'class="mobile-search-link"' in html
    assert 'href="/search?purpose=explore' in html
    assert 'autofocus=1' in html or 'focus=1' in html

    # 5. 홈 화면 검색창은 탐색 탭(/explore)으로 완전히 분리되어 홈 헤더/본문에서 제거됨
    assert 'class="home-search-box integrated-search-field"' not in html

    # 6. CSS 내 워드마크 가시성, 햄버거 아이콘 20px 사양, 상단 브랜드 스트립 하단 구분선 제거(border-bottom: none) 검증
    from pathlib import Path
    app_css = Path("frontend/assets/css/app.css").read_text(encoding="utf-8")
    responsive_css = Path("frontend/assets/css/responsive.css").read_text(encoding="utf-8")
    assert ".brand-strip {\n  display: flex;\n  align-items: center;\n  height: 64px;\n  min-height: 64px;\n  padding: 0 20px;\n  background: #FFFFFF;\n  border-bottom: none !important;" in app_css
    assert ".brand-strip-home {\n  position: relative;\n  display: flex;\n  align-items: center;\n  justify-content: space-between;\n  height: 64px;\n  min-height: 64px;\n  padding: 0 20px;\n  background: #FFFFFF;\n  border-bottom: none !important;" in app_css
    assert ".home-hamburger-btn svg {\n  width: 20px;\n  height: 20px;\n  stroke-width: 1.7;\n  display: block;\n}" in app_css
    assert ".app-shell .brand-strip:not(.brand-strip-home) .brand-wordmark-image" in responsive_css
    assert ".app-shell .brand-strip-home .brand-wordmark-image" in responsive_css
    assert "display: block !important;" in responsive_css

    # 7. 하단 4개 탭 유지 확인
    assert 'href="/home"' in html
    assert 'href="/vanity"' in html
    assert 'href="/analysis"' in html
    assert 'href="/me"' in html


def test_non_home_pages_keep_standard_brand_strip(guest_client):
    """비홈 화면(화장대, 통합 분석, 마이 아카이브)의 공통 헤더 규칙 검증:
    1. 화장대 & 통합 분석: 좌측 심볼 + 화면 제목, 우측 검색 아이콘만 노출, 프로필 아이콘 제거
    2. 마이 아카이브: 좌측 심볼 + 화면 제목, 검색 및 프로필 아이콘 모두 제거
    3. 전 화면 공통: 중복 프로필 아이콘 제거
    """
    # 1. 화장대 (/vanity)
    vanity_res = guest_client.get("/vanity")
    assert vanity_res.status_code == 200
    v_html = vanity_res.text
    assert "brand-strip-home" not in v_html
    assert "home-hamburger-btn" not in v_html
    assert "/static/img/brand/symbol/beauty-archive_symbol.svg" in v_html
    assert "내 화장대" in v_html
    assert 'class="mobile-search-link"' in v_html
    assert 'href="/search?purpose=explore"' in v_html
    assert 'class="mobile-account-link"' not in v_html

    # 2. 통합 분석 (/analysis)
    analysis_res = guest_client.get("/analysis")
    assert analysis_res.status_code == 200
    a_html = analysis_res.text
    assert "brand-strip-home" not in a_html
    assert "home-hamburger-btn" not in a_html
    assert "/static/img/brand/symbol/beauty-archive_symbol.svg" in a_html
    assert '<h1 class="mobile-header-title">분석</h1>' in a_html
    assert 'class="mobile-search-link"' in a_html
    assert 'href="/search?purpose=explore"' in a_html
    assert 'class="mobile-account-link"' not in a_html

    # 3. 마이 아카이브 (/me)
    me_res = guest_client.get("/me")
    assert me_res.status_code == 200
    m_html = me_res.text
    assert "brand-strip-home" not in m_html
    assert "home-hamburger-btn" not in m_html
    assert "/static/img/brand/symbol/beauty-archive_symbol.svg" in m_html
    assert "마이 아카이브" in m_html
    # 마이 아카이브 화면 헤더에서는 검색과 프로필 아이콘 모두 제거
    assert 'class="mobile-search-link"' not in m_html
    assert 'class="mobile-account-link"' not in m_html
    assert 'class="brand-strip-actions"' not in m_html

    # 4. 탐색 (/explore): 헤더 우측 상단 중복 🔍 아이콘 제거 (본문 검색창만 존재)
    explore_res = guest_client.get("/explore")
    assert explore_res.status_code == 200
    e_html = explore_res.text
    assert 'class="mobile-search-link"' not in e_html


from sqlalchemy import text


def test_home_content_card_image_badge(guest_client, db_session):
    """탐색 제품 카드가 올바른 텍스트 구조를 사용하는지 확인한다."""
    with db_session() as db:
        db.execute(text(
            "INSERT INTO evidence_source (source_id, source_name, source_url, source_type, accessed_at) VALUES "
            "(4, '올리브영', 'https://www.oliveyoung.co.kr', 'retailer_page', NULL)"
        ))
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, ingredients_raw, "
            "functional_check_status, functional_checked_at, verification_status, source_id, product_version, volume, price, image_url) "
            "VALUES (8, 'G8', '독도 토너', '라운드랩', 'toner', '정제수', 'not_registered', NULL, 'verified', 4, '2026-12-10', '200ml', 16900, 'https://example.com/tokdo.jpg')"
        ))
        db.commit()

    search_res = guest_client.get("/search?purpose=explore&q=독도")
    assert search_res.status_code == 200
    assert 'class="home-card-img-badge"' not in search_res.text


def test_bottom_navigation_spec(guest_client):
    """올리브영·화해 레퍼런스 기반 경량 하단 내비게이션 사양 및 라우트/접근성 검증.
    
    1. 4개 탭 구조 및 라우트 무결성: /home, /vanity, /analysis, /me
    2. 활성 탭 active 및 aria-current="page" 검증
    3. CSS 디자인 토큰 검증:
       - 아이콘 크기: 19~20px (20px)
       - 아이콘 선 두께: 1.6~1.8px (1.7)
       - 라벨 폰트 크기: 10~11px (10.5px)
       - 아이콘-라벨 간격: 2.5~3px (2.5px)
       - 콘텐츠 높이: 56px
       - 최소 터치 타깃: 48x48px (min-width/height 48px)
       - 활성/비활성 색상: #356AE6 / #858B95
    """
    # 1. 렌더링 마크업 검증 (홈 화면 진입 시)
    response = guest_client.get("/home")
    assert response.status_code == 200
    html = response.text

    assert '<nav class="bottom-tab' in html
    assert 'href="/home" class="tab-item active" aria-current="page"' in html
    assert 'href="/explore" class="tab-item' in html
    assert 'href="/vanity" class="tab-item' in html
    assert 'href="/analysis" class="tab-item' in html
    assert 'href="/me" class="tab-item' in html

    # 탭 라벨 5개 확인
    assert '<span class="tab-label">홈</span>' in html
    assert '<span class="tab-label">탐색</span>' in html
    assert '<span class="tab-label">화장대</span>' in html
    assert '<span class="tab-label">분석</span>' in html
    assert '<span class="tab-label">마이 아카이브</span>' in html

    # 2. 타 탭 활성화 검증 (/vanity)
    vanity_res = guest_client.get("/vanity")
    assert vanity_res.status_code == 200
    assert 'href="/vanity" class="tab-item active" aria-current="page"' in vanity_res.text

    # 3. CSS 파일 내 정밀 사양 토큰 검증
    from pathlib import Path
    css_content = Path("frontend/assets/css/app.css").read_text(encoding="utf-8")

    assert "--tab-content-height: 56px;" in css_content
    assert "border-top: 1px solid #ECEEF2;" in css_content
    assert "width: 20px;" in css_content
    assert "height: 20px;" in css_content
    assert "stroke-width: 1.7;" in css_content
    assert "font-size: 10.5px;" in css_content
    assert "gap: 2.5px;" in css_content
    assert "min-width: 48px;" in css_content
    assert "min-height: 48px;" in css_content
    assert "color: #858B95;" in css_content
    assert "color: #356AE6;" in css_content
    assert "width: 20%;" in css_content
    assert "max-width: 20%;" in css_content
    assert "width: 25%;" not in css_content
    assert "max-width: 25%;" not in css_content


def test_home_critical_fixes(guest_client, db_session):
    """TASK 01 검증:
    1. 미구현 다이어리/캘린더 섹션 완전 제거 확인
    2. 위험/안전 오인 소지 카피('유의', '양호', '25종 주의') 제거 및 중립적 팩트 카피 확인
    3. 하단 5개 네비게이션 탭 무결성 확인
    """
    from sqlalchemy import text

    # 1. 빈 화장대 상태 (Empty State)
    res = guest_client.get("/home")
    assert res.status_code == 200
    html = res.text

    # 캘린더/다이어리 더미 요소 부재 확인
    assert "오늘의 다이어리" not in html
    assert "home-calendar-card" not in html
    assert "btn-calendar-record-action" not in html
    assert "btn-calendar-today-link" not in html

    # 단정적/위험 오인 카피 부재 확인
    assert "유의" not in html
    assert "양호" not in html
    assert "25종 주의" not in html

    # 화장대 등록 안내 노출 및 5개 탭 확인
    assert "내 화장대에 제품을 채워보세요" in html
    assert '<span class="tab-label">홈</span>' in html
    assert '<span class="tab-label">탐색</span>' in html
    assert '<span class="tab-label">화장대</span>' in html
    assert '<span class="tab-label">분석</span>' in html
    assert '<span class="tab-label">마이 아카이브</span>' in html

    # 2. 제품 등록 후 상태 (Populated State)
    with db_session() as db:
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, functional_check_status) VALUES "
            "(1, 'G1', '클렌저 P', 'A', 'cleanser', 'unconfirmed'), "
            "(2, 'G2', '토너 X', 'A', 'toner', 'unconfirmed')"
        ))
        db.commit()

    guest_client.post("/api/vanity", json={"product_id": 1, "routine_types": ["main"]})
    guest_client.post("/api/vanity", json={"product_id": 2, "routine_types": ["main"]})

    res2 = guest_client.get("/home")
    assert res2.status_code == 200
    html2 = res2.text

    # 캘린더 부재 재확인
    assert "오늘의 다이어리" not in html2
    assert "home-calendar-card" not in html2

    # 위험/안전 편향 카피 부재 및 객관적 팩트 카피 확인
    assert "기능성 5축 밸런스" in html2
    assert "성분 겹침" in html2
    assert "알레르기 고시 성분" in html2
    assert "전성분 정보 없음" in html2
    assert "검출" not in html2
    assert "유의" not in html2
    assert "양호" not in html2
    assert "25종 주의" not in html2


def test_home_allergen_complete_with_allergens(guest_client, db_session):
    """TASK 01.1 검증 1: 전성분이 제공되고 알레르기 유발 고시 성분이 표기된 경우."""
    from sqlalchemy import text

    with db_session() as db:
        db.execute(text(
            "INSERT INTO evidence_source (source_id, source_name, source_type) VALUES (3, '식약처 고시', 'mfds_notice')"
        ))
        db.execute(text(
            "INSERT INTO allergen (allergen_id, allergen_name, match_names, source_id) VALUES "
            "(1, '리모넨', '리모넨', 3), (2, '리날룰', '리날룰', 3)"
        ))
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, ingredients_raw, functional_check_status) VALUES "
            "(101, 'G101', '시트러스 세럼', '브랜드A', 'ampoule', '정제수, 글리세린, 리모넨, 리날룰', 'unconfirmed')"
        ))
        db.execute(text(
            "INSERT INTO product_allergen (product_id, allergen_id, raw_ingredient_name) VALUES "
            "(101, 1, '리모넨'), (101, 2, '리날룰')"
        ))
        db.commit()

    guest_client.post("/api/vanity", json={"product_id": 101, "routine_types": ["main"]})
    res = guest_client.get("/home")
    assert res.status_code == 200
    html = res.text

    assert "1개 제품 표기" in html
    assert "리모넨" in html
    assert "리날룰" in html
    assert "검출" not in html
    assert "검출 성분 없음" not in html


def test_home_allergen_complete_without_allergens(guest_client, db_session):
    """TASK 01.1 검증 2: 전성분이 제공되고 고시 알레르기 성분이 표기되지 않은 경우."""
    from sqlalchemy import text

    with db_session() as db:
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, ingredients_raw, functional_check_status) VALUES "
            "(102, 'G102', '마일드 토너', '브랜드B', 'toner', '정제수, 부틸렌글라이콜, 판테놀', 'unconfirmed')"
        ))
        db.commit()

    guest_client.post("/api/vanity", json={"product_id": 102, "routine_types": ["main"]})
    res = guest_client.get("/home")
    assert res.status_code == 200
    html = res.text

    assert "표기된 고시 성분 없음" in html
    assert "고시 알레르기 유발 성분 표기 없음" in html
    assert "검출" not in html
    assert "검출 성분 없음" not in html


def test_home_allergen_missing_ingredients_all(guest_client, db_session):
    """TASK 01.1 검증 3: 루틴의 모든 제품이 전성분 미제공 상태인 경우."""
    from sqlalchemy import text

    with db_session() as db:
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, ingredients_raw, functional_check_status) VALUES "
            "(103, 'G103', '노인포 크림', '브랜드C', 'lotion/cream', NULL, 'unconfirmed')"
        ))
        db.commit()

    guest_client.post("/api/vanity", json={"product_id": 103, "routine_types": ["main"]})
    res = guest_client.get("/home")
    assert res.status_code == 200
    html = res.text

    assert "전성분 정보 없음" in html
    assert "전성분 미제공" in html
    assert "표기된 고시 성분 없음" not in html
    assert "검출" not in html


def test_home_allergen_mixed_routine(guest_client, db_session):
    """TASK 01.1 검증 4: 전성분 제공 제품과 미제공 제품이 혼합된 루틴."""
    from sqlalchemy import text

    with db_session() as db:
        db.execute(text(
            "INSERT INTO evidence_source (source_id, source_name, source_type) VALUES (3, '식약처 고시', 'mfds_notice')"
        ))
        db.execute(text(
            "INSERT INTO allergen (allergen_id, allergen_name, match_names, source_id) VALUES "
            "(1, '리모넨', '리모넨', 3)"
        ))
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, ingredients_raw, functional_check_status) VALUES "
            "(104, 'G104', '클린 클렌저', '브랜드D', 'cleanser', '정제수, 판테놀', 'unconfirmed'), "
            "(105, 'G105', '미제공 토너', '브랜드E', 'toner', NULL, 'unconfirmed'), "
            "(106, 'G106', '향료 로션', '브랜드F', 'lotion/cream', '정제수, 글리세린, 리모넨', 'unconfirmed')"
        ))
        db.execute(text(
            "INSERT INTO product_allergen (product_id, allergen_id, raw_ingredient_name) VALUES "
            "(106, 1, '리모넨')"
        ))
        db.commit()

    # 4a. 고시 성분 없는 제공 제품(104) + 전성분 미제공 제품(105)
    guest_client.post("/api/vanity", json={"product_id": 104, "routine_types": ["main"]})
    guest_client.post("/api/vanity", json={"product_id": 105, "routine_types": ["main"]})

    res = guest_client.get("/home")
    assert res.status_code == 200
    html = res.text

    assert "전성분 미제공 제품 포함" in html
    assert "일부 제품 전성분 미제공" in html
    assert "표기된 고시 성분 없음" not in html
    assert "검출" not in html

    # 4b. 알레르기 표기 제품(106) 추가: 고시 성분 표기 + 미제공 안내
    guest_client.post("/api/vanity", json={"product_id": 106, "routine_types": ["main"]})
    res_with_allergen = guest_client.get("/home")
    assert res_with_allergen.status_code == 200
    html_with_allergen = res_with_allergen.text

    assert "1개 제품 표기" in html_with_allergen
    assert "리모넨" in html_with_allergen
    assert "(전성분 미제공 제품 포함)" in html_with_allergen
    assert "검출" not in html_with_allergen


def test_home_overlap_branches(guest_client, db_session):
    """홈 성분 겹침 카드 문구 분기 검증:
    - 제품 0~1개: '분석 대기', '제품 2개 이상 시 분석'
    - 제품 2개 이상인데 겹침 없음: '성분 겹침 없음', '겹치는 주요 성분이 없어요'
    - 제품 2개 이상이고 겹침 있음: '성분 겹침 N건', 겹치는 성분/기능성명
    """
    from sqlalchemy import text

    with db_session() as db:
        db.execute(text(
            "INSERT INTO evidence_source (source_id, source_name, source_type) VALUES (5, '식약처 고시', 'mfds_notice')"
        ))
        db.execute(text(
            "INSERT INTO ingredient (ingredient_id, standard_name, english_name) VALUES "
            "(201, '나이아신아마이드', 'Niacinamide'), "
            "(202, '아데노신', 'Adenosine'), "
            "(203, '판테놀', 'Panthenol')"
        ))
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, functional_check_status, source_id) VALUES "
            "(201, 'G201', '미백 세럼', '브랜드A', 'ampoule', 'registered', 5), "
            "(202, 'G202', '수분 크림', '브랜드B', 'lotion/cream', 'not_registered', 5), "
            "(203, 'G203', '미백 주름 토너', '브랜드C', 'toner', 'registered', 5)"
        ))
        db.execute(text(
            "INSERT INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) VALUES "
            "(201, 1, '나이아신아마이드', 201, 'mapped'), "
            "(202, 1, '판테놀', 203, 'mapped'), "
            "(203, 1, '나이아신아마이드', 201, 'mapped'), "
            "(203, 2, '아데노신', 202, 'mapped')"
        ))
        db.execute(text(
            "INSERT INTO functional_cosmetics_claim (product_id, functional_category_id, api_efficacy_text, is_estimated, mapping_status, verification_status, taxonomy_version) VALUES "
            "(201, 'FT01', '미백에 도움', 0, 'mapped', 'verified', '1.0'), "
            "(203, 'FT01', '미백에 도움', 0, 'mapped', 'verified', '1.0'), "
            "(203, 'FT02', '주름개선에 도움', 0, 'mapped', 'verified', '1.0')"
        ))
        db.commit()

    # 1. 제품 1개만 있을 때
    guest_client.post("/api/vanity", json={"product_id": 201, "routine_types": ["main"]})
    res1 = guest_client.get("/home")
    assert res1.status_code == 200
    assert "분석 대기" in res1.text
    assert "제품 2개 이상 시 분석" in res1.text

    # 2. 제품 2개 추가되었으나 겹치는 주요 성분/기능성이 없을 때 (201: 미백/나이아신아마이드 vs 202: 판테놀)
    guest_client.post("/api/vanity", json={"product_id": 202, "routine_types": ["main"]})
    res2 = guest_client.get("/home")
    assert res2.status_code == 200
    assert "성분 겹침 없음" in res2.text
    assert "겹치는 주요 성분이 없어요" in res2.text
    assert "제품 2개 이상 시 분석" not in res2.text

    # 3. 겹치는 성분/기능성이 있는 제품 추가 (203: 미백/나이아신아마이드)
    guest_client.post("/api/vanity", json={"product_id": 203, "routine_types": ["main"]})
    res3 = guest_client.get("/home")
    assert res3.status_code == 200
    assert "성분 겹침" in res3.text
    assert "나이아신아마이드" in res3.text or "미백" in res3.text
    assert "제품 2개 이상 시 분석" not in res3.text






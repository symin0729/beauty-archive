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

    # 2. 좌측 햄버거 메뉴: /me 연결, 하단 탭 아이콘과 동일한 20px 크기 및 stroke-width 1.7
    assert 'class="home-hamburger-btn"' in html
    assert 'href="/me"' in html
    assert 'aria-label="전체 메뉴 열기"' in html
    assert '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7"' in html
    assert '<line x1="3.5" y1="6" x2="20.5" y2="6"' in html

    # 3. 중앙 로고: 심볼 + 워드마크
    assert 'class="brand-logo-link"' in html
    assert 'href="/home"' in html
    assert '/static/img/brand/symbol/beauty-archive_symbol.svg' in html
    assert '/static/img/brand/logo/beauty-archive_wordmark.svg' in html

    # 4. 우측 균형용 스페이서 확인 (우측에 별도 검색/프로필 아이콘 없음)
    assert 'class="brand-strip-spacer"' in html

    # 5. 통합 검색창: 좌측 블루 돋보기 아이콘 및 플레이스홀더
    assert 'class="home-search-box"' in html
    assert 'class="home-search-submit-btn"' in html
    assert 'stroke="#356AE6"' in html
    assert 'placeholder="제품명, 브랜드, 성분을 검색해 보세요"' in html
    assert 'name="purpose" value="explore"' in html

    # 6. CSS 내 워드마크 가시성, 햄버거 아이콘 20px 사양, 상단 브랜드 스트립 하단 구분선 제거(border-bottom: none) 검증
    from pathlib import Path
    app_css = Path("frontend/assets/css/app.css").read_text(encoding="utf-8")
    responsive_css = Path("frontend/assets/css/responsive.css").read_text(encoding="utf-8")
    assert ".brand-strip {\n  display: flex;\n  align-items: center;\n  height: 64px;\n  min-height: 64px;\n  padding: 0 20px;\n  background: #FFFFFF;\n  border-bottom: none;" in app_css
    assert ".brand-strip-home {\n  position: relative;\n  display: flex;\n  align-items: center;\n  justify-content: space-between;\n  height: 64px;\n  min-height: 64px;\n  padding: 0 20px;\n  background: #FFFFFF;\n  border-bottom: none;" in app_css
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
    assert "통합 분석" in a_html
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


from sqlalchemy import text


def test_home_content_card_image_badge(guest_client, db_session):
    """홈 화면 콘텐츠 카드 이미지 우측 하단 뱃지 렌더링 및 타 화면 격리 검증.
    
    - 올리브영 UI 스타일: 이미지 우측 하단에 반투명 뱃지 노출
    - 실제 데이터(category)가 있을 때만 한글 카테고리명 표시
    - 타 화면(검색 등)에는 적용되지 않음
    """
    with db_session() as db:
        db.execute(text(
            "INSERT INTO evidence_source (source_id, source_name, source_url, source_type, accessed_at) VALUES "
            "(4, '올리브영', 'https://www.oliveyoung.co.kr', 'retailer_page', NULL)"
        ))
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, ingredients_raw, "
            "functional_check_status, functional_checked_at, verification_status, source_id, product_version, volume, image_url) "
            "VALUES (8, 'G8', '독도 토너', '라운드랩', 'toner', '정제수', 'not_registered', NULL, 'verified', 4, '2026-12-10', '200ml', 'https://example.com/tokdo.jpg')"
        ))
        db.commit()

    response = guest_client.get("/home")
    assert response.status_code == 200
    html = response.text

    # 1. 홈 카드 이미지 래퍼 내 우측 하단 뱃지 노출 확인 (카테고리: 토너)
    assert 'class="home-card-img-badge"' in html
    assert '토너' in html

    # 2. 검색 화면 등 타 페이지에서는 home-card-img-badge가 노출되지 않음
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
    assert 'href="/vanity" class="tab-item' in html
    assert 'href="/analysis" class="tab-item' in html
    assert 'href="/me" class="tab-item' in html

    # 탭 라벨 4개 확인
    assert '<span class="tab-label">홈</span>' in html
    assert '<span class="tab-label">화장대</span>' in html
    assert '<span class="tab-label">통합 분석</span>' in html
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




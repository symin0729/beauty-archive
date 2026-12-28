"""TASK 02 검증 테스트: 하단 5개 탭 내비게이션, 활성 탭 라우팅, 모달 표시, 검색 초기 렌더링 일관성.

- TASK 02-A: 하단 5개 탭 너비 사양 (width: 20%, max-width: 20%, 25% 잔재 제거)
- TASK 02-B: 제품 상세 및 성분 아카이브(/ingredients, /ingredients/{id}) 활성 탭 탐색('explore') 또는 맥락 탭 유지
- TASK 02-C: 프로필 화면(/profile) 건너뛰기 액션 주소가 마이 아카이브(/me)로 연결
- TASK 02-D: 공통 확인 모달(confirm.html)의 show_bottom_tab = false 표준화 (desktop-only-nav)
- TASK 02-E: 화장대 제품 검색(/search?purpose=vanity) 초기 진입 시 클라이언트 리다이렉트 및 깜빡임 없이 즉시 목록 렌더링
"""
from pathlib import Path
from sqlalchemy import text


def test_task02_a_tab_item_width_spec():
    """TASK 02-A: 하단 5개 탭 균등 분배(20%) 및 기존 4탭 사양(25%) 잔재 제거 검증."""
    css_content = Path("frontend/assets/css/app.css").read_text(encoding="utf-8")
    assert "width: 20%;" in css_content
    assert "max-width: 20%;" in css_content
    assert "width: 25%;" not in css_content
    assert "max-width: 25%;" not in css_content


def test_task02_b_active_tab_routing(guest_client, db_session):
    """TASK 02-B: 제품 상세 및 성분 아카이브 화면의 활성 탭 일관성 검증."""
    # 1. 테스트 데이터 시딩
    with db_session() as db:
        db.execute(text(
            "INSERT OR IGNORE INTO evidence_source (source_id, source_name, source_type) VALUES (4, '테스트 소스', 'retailer_page')"
        ))
        db.execute(text(
            "INSERT OR IGNORE INTO product (product_id, goods_no, product_name, brand, category, verification_status, source_id, functional_check_status) "
            "VALUES (901, 'G901', '테스트 토너', '테스트브랜드', 'toner', 'verified', 4, 'unconfirmed')"
        ))
        db.execute(text(
            "INSERT OR IGNORE INTO ingredient (ingredient_id, standard_name) "
            "VALUES (901, '테스트성분')"
        ))
        db.commit()

    # 2. 제품 상세 직접 진입 -> 탐색(explore) 탭 활성화
    res_product = guest_client.get("/products/901")
    assert res_product.status_code == 200
    p_html = res_product.text
    assert 'href="/explore" class="tab-item active" aria-current="page"' in p_html
    assert 'href="/home" class="tab-item active"' not in p_html

    # 3. 제품 상세 맥락별 진입 (화장대에서 진입 시) -> 화장대(vanity) 탭 활성화
    res_product_vanity = guest_client.get("/products/901?back_url=/vanity")
    assert res_product_vanity.status_code == 200
    pv_html = res_product_vanity.text
    assert 'href="/vanity" class="tab-item active" aria-current="page"' in pv_html
    assert 'href="/explore" class="tab-item active"' not in pv_html

    # 4. 성분 아카이브 목록(/ingredients) -> 탐색(explore) 탭 활성화
    res_ing_search = guest_client.get("/ingredients")
    assert res_ing_search.status_code == 200
    is_html = res_ing_search.text
    assert 'href="/explore" class="tab-item active" aria-current="page"' in is_html
    assert 'href="/home" class="tab-item active"' not in is_html

    # 5. 성분 상세(/ingredients/{id}) -> 탐색(explore) 탭 활성화
    res_ing_detail = guest_client.get("/ingredients/901")
    assert res_ing_detail.status_code == 200
    id_html = res_ing_detail.text
    assert 'href="/explore" class="tab-item active" aria-current="page"' in id_html
    assert 'href="/home" class="tab-item active"' not in id_html


def test_task02_c_profile_skip_link(member_client):
    """TASK 02-C: 프로필 화면의 건너뛰기 액션이 /me 로 올바르게 연결되는지 검증."""
    res = member_client.get("/profile")
    assert res.status_code == 200
    html = res.text
    assert '<a href="/me" class="btn btn-secondary flex-1">건너뛰기</a>' in html
    assert '<a href="/vanity" class="btn btn-secondary flex-1">건너뛰기</a>' not in html


def test_task02_d_confirm_modal_bottom_tab_visibility():
    """TASK 02-D: 공통 확인 화면에서 show_bottom_tab = false 가 설정되어 모바일에서 하단 탭이 숨겨지는지 검증."""
    confirm_template = Path("frontend/common/components/confirm.html").read_text(encoding="utf-8")
    assert "{% set show_bottom_tab = false %}" in confirm_template
    assert "hide_bottom_tabs" not in confirm_template


def test_task02_e_search_page_initial_rendering(guest_client, db_session):
    """TASK 02-E: /search?purpose=vanity 및 view=all 진입 시 클라이언트 리다이렉트 및 깜빡임 없이 즉시 렌더링 검증."""
    with db_session() as db:
        db.execute(text(
            "INSERT OR IGNORE INTO evidence_source (source_id, source_name, source_type) VALUES (4, '테스트 소스', 'retailer_page')"
        ))
        db.execute(text(
            "INSERT OR IGNORE INTO product (product_id, goods_no, product_name, brand, category, verification_status, source_id, functional_check_status) "
            "VALUES (902, 'G902', '즉시렌더링 토너', '테스트브랜드', 'toner', 'verified', 4, 'unconfirmed')"
        ))
        db.commit()

    # 1. /search?purpose=vanity 단독 진입 시 (검색 전 안내 뷰가 깜빡임/리다이렉트 없이 렌더링)
    res_vanity = guest_client.get("/search?purpose=vanity")
    assert res_vanity.status_code == 200
    html_vanity = res_vanity.text
    assert "visibility: hidden;" not in html_vanity
    assert "location.replace" not in html_vanity
    assert "검색어를 입력하거나 카테고리를 선택해 주세요." in html_vanity

    # 2. /search?purpose=vanity&view=all 진입 시 (전체 카탈로그 목록이 깜빡임/리다이렉트 없이 즉시 렌더링)
    res_all = guest_client.get("/search?purpose=vanity&view=all")
    assert res_all.status_code == 200
    html_all = res_all.text
    assert "visibility: hidden;" not in html_all
    assert "location.replace" not in html_all
    assert "즉시렌더링 토너" in html_all
    assert "검색 결과" in html_all


def test_task02_f_archive_and_profile_separation(guest_client, member_client):
    """TASK 02-F: 아카이브 탭(뷰티 다이어리)과 마이 프로필 화면의 책임 분리 및 내비게이션 라우팅 검증."""
    # 1. 홈 화면(/home): 우측 상단 프로필 링크가 /me 로 연결되고, 하단 홈 탭이 active 상태
    res_home = guest_client.get("/home")
    assert res_home.status_code == 200
    home_html = res_home.text
    assert 'href="/me" class="header-action-btn" aria-label="마이 프로필"' in home_html
    assert 'href="/home" class="tab-item active" aria-current="page"' in home_html
    assert 'href="/diary" class="tab-item active"' not in home_html

    # 2. 아카이브 탭(/diary): 뷰티 다이어리 전용 화면 렌더링, 하단 아카이브 탭 active
    res_diary = guest_client.get("/diary")
    assert res_diary.status_code == 200
    diary_html = res_diary.text
    # 뷰티 다이어리 필수 요소 포함 확인
    assert "TODAY'S SKIN NOTE" in diary_html
    assert "피부 컨디션" in diary_html
    assert "오늘 진행한 루틴" in diary_html
    assert "피부 일기 메모" in diary_html
    assert "오늘의 뷰티 다이어리 저장하기" in diary_html
    # 프로필 관리 및 계정 관련 요소는 제거됨 확인
    assert "내 피부 프로필" not in diary_html
    assert "내 아카이브 활동" not in diary_html
    assert "개인정보 처리방침" not in diary_html
    assert "내 정보 전체 지우기" not in diary_html
    # 내비게이션 활성 상태 확인
    assert 'href="/diary" class="tab-item active" aria-current="page"' in diary_html
    assert 'href="/home" class="tab-item active"' not in diary_html

    # 3. 마이 프로필 화면(/me): 프로필 및 활동/계정 관리 화면 렌더링, 하단 아카이브 탭은 비활성
    res_me = member_client.get("/me")
    assert res_me.status_code == 200
    me_html = res_me.text
    # 프로필 관리/활동/계정 요소 포함 확인
    assert "내 피부 프로필" in me_html
    assert "내 아카이브 활동" in me_html
    assert "개인정보 처리방침" in me_html
    assert "내 정보 전체 지우기" in me_html
    assert "내 분석·비교 기록" in me_html
    assert "내 화장대 관리" in me_html
    assert "카테고리 탐색" in me_html
    # 뷰티 다이어리 요소는 제거됨 확인
    assert "TODAY'S SKIN NOTE" not in me_html
    assert "오늘의 뷰티 다이어리 저장하기" not in me_html
    # 하단 아카이브 탭 활성화되지 않음 확인
    assert 'href="/diary" class="tab-item active"' not in me_html
    # 상단 뒤로가기 링크 확인
    assert 'href="/home" class="header-back"' in me_html


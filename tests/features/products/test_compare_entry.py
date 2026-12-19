"""TASK 04: 첫 제품 비교 진입 경로 및 탐색 목록 비교 담기 액션 테스트."""
from sqlalchemy import text


def seed_test_products(db_session):
    with db_session() as db:
        db.execute(
            text(
                "INSERT INTO product (product_id, goods_no, product_name, brand, category, "
                "ingredients_raw, functional_check_status, verification_status, product_version) VALUES "
                "(1, 'p1', '테스트 토너', '더마랩', 'toner', '정제수, 글리세린', 'unconfirmed', 'verified', 'v1'), "
                "(2, 'p2', '테스트 크림', '더마랩', 'lotion/cream', '정제수, 병풀추출물', 'unconfirmed', 'verified', 'v1'), "
                "(3, 'p3', '테스트 앰플', '더마랩', 'ampoule', '정제수, 나이아신아마이드', 'unconfirmed', 'verified', 'v1'), "
                "(4, 'p4', '테스트 선크림', '더마랩', 'suncare', '정제수, 티타늄디옥사이드', 'unconfirmed', 'verified', 'v1')"
            )
        )
        db.commit()


def test_home_compare_cta_direct_link(guest_client):
    """홈 화면의 제품 비교 히어로 CTA가 /search?purpose=compare로 직접 연결되는지 확인."""
    res = guest_client.get('/home')
    assert res.status_code == 200
    html = res.text
    assert 'class="btn-hero-compare"' in html
    assert 'href="/search?purpose=compare"' in html
    assert 'href="/analysis#compare" class="btn-hero-compare"' not in html
    assert 'class="btn-hero-compare" href="/analysis#compare"' not in html


def test_explore_cards_have_vanity_and_compare_actions(guest_client, db_session):
    """탐색 모드 제품 카드에서 화장대 추가 액션과 + 비교 담기 액션이 모두 제공되는지 확인."""
    seed_test_products(db_session)
    res = guest_client.get('/search?purpose=explore&q=테스트')
    assert res.status_code == 200
    html = res.text

    # 화장대 추가 액션 보존 확인
    assert '+ 화장대에 추가' in html
    assert 'data-add-to-vanity' in html

    # + 비교 담기 액션 추가 확인
    assert '+ 비교 담기' in html
    assert 'btn-explore-compare' in html

    # 기준 제품이 없는 상태에서 제품 1의 링크는 base_product_id=1로 설정되어야 함
    assert '/search?purpose=compare&amp;base_product_id=1' in html or '/search?purpose=compare&base_product_id=1' in html


def test_explore_card_with_base_product_adds_second_product(guest_client, db_session):
    """기준 제품 A가 이미 있는 경우, 새 제품이 B로 추가되고 기존 제품은 중복/자기자신 비교 방지되는지 확인."""
    seed_test_products(db_session)
    res = guest_client.get('/search?purpose=explore&q=테스트&base_product_id=1')
    assert res.status_code == 200
    html = res.text

    # 제품 1은 이미 기준 제품이므로 '선택한 제품'으로 표시되어 추가 차단
    assert '선택한 제품' in html

    # 제품 2는 비교 대상 B(product_ids=2)로 추가되는 링크 생성 확인
    expected_url_p2 = '/search?purpose=compare&amp;base_product_id=1&amp;product_ids=2'
    expected_url_p2_plain = '/search?purpose=compare&base_product_id=1&product_ids=2'
    assert (expected_url_p2 in html) or (expected_url_p2_plain in html)


def test_explore_card_with_two_products_adds_third_product(guest_client, db_session):
    """기준 제품 1과 비교 대상 2가 있는 경우, 제품 3이 C(product_ids=3)로 추가되는지 확인."""
    seed_test_products(db_session)
    res = guest_client.get('/search?purpose=explore&q=테스트&base_product_id=1&product_ids=2')
    assert res.status_code == 200
    html = res.text

    # 제품 3은 C로 추가되는 링크 생성 확인
    expected_url_p3 = 'product_ids=2&amp;product_ids=3'
    expected_url_p3_plain = 'product_ids=2&product_ids=3'
    assert (expected_url_p3 in html) or (expected_url_p3_plain in html)


def test_explore_card_max_three_products_blocks_fourth(guest_client, db_session):
    """기준 1개 + 비교 2개로 최대 3개가 선택된 경우 4번째 제품 추가가 차단되고 안내되는지 확인."""
    seed_test_products(db_session)
    res = guest_client.get('/search?purpose=explore&q=테스트&base_product_id=1&product_ids=2&product_ids=3')
    assert res.status_code == 200
    html = res.text

    # 최대 3개 완료 안내 확인
    assert '최대 3개 완료' in html
    # 4번째 제품(p4)을 추가하는 링크는 없어야 함
    assert 'product_ids=4' not in html


def test_product_detail_and_search_compare_continuity(guest_client, db_session):
    """제품 상세 화면의 기존 '이 제품으로 비교하기' 기능 및 카테고리/검색어 파라미터 보존 확인."""
    seed_test_products(db_session)

    # 제품 상세 화면
    res_detail = guest_client.get('/products/1')
    assert res_detail.status_code == 200
    assert '이 제품으로 비교하기' in res_detail.text
    assert 'base_product_id=1' in res_detail.text

    # 카테고리 필터와 함께 탐색 시 파라미터 보존 확인
    res_cat = guest_client.get('/search?purpose=explore&category=toner&q=테스트')
    assert res_cat.status_code == 200
    assert 'category=toner' in res_cat.text

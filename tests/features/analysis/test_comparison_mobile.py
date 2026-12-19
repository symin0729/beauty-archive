"""TASK 03: 모바일 비교 화면 반응형 레이아웃 및 성분 가독성 회귀 방지 테스트."""
from sqlalchemy import text


def seed_comparison_products(db_session):
    with db_session() as db:
        # 긴 제품명, 긴 성분명, 결측 성분을 포함한 3개 제품 시드
        db.execute(
            text(
                "INSERT INTO product ("
                "product_id, goods_no, product_name, brand, category, "
                "ingredients_raw, functional_check_status, verification_status, product_version"
                ") VALUES ("
                "101, 'p101', '하이드록시프로필트라이모늄 수분 폭탄 고농축 리페어 앰플 크림', '더마바이오테크랩', 'ampoule', "
                "'정제수, 글리세린, 하이드록시프로필트라이모늄하이알루로네이트, 카프릴릭/카프릭트라이글리세라이드, 나이아신아마이드, 아데노신, 리모넨', "
                "'registered', 'verified', 'v1'"
                "), ("
                "102, 'p102', '시카 진정 배리어 카밍 모이스처라이저 토너 로션', '에스테틱사이언스', 'lotion/cream', "
                "'정제수, 부틸렌글라이콜, 병풀추출물, 세라마이드엔피, 다이프로필렌글라이콜, 향료', "
                "'not_registered', 'verified', 'v1'"
                "), ("
                "103, 'p103', '전성분 미기재 샘플 테스트 에센스', '미확인브랜드', 'essence', "
                "NULL, 'unconfirmed', 'manual_review', 'v1'"
                ")"
            )
        )
        db.execute(
            text(
                "INSERT INTO ingredient (ingredient_id, standard_name) VALUES "
                "(10, '정제수'), (11, '글리세린'), (12, '하이드록시프로필트라이모늄하이알루로네이트'), "
                "(13, '카프릴릭/카프릭트라이글리세라이드'), (14, '나이아신아마이드'), (15, '아데노신'), "
                "(16, '부틸렌글라이콜'), (17, '병풀추출물'), (18, '세라마이드엔피')"
            )
        )
        # 101, 102 제품 성분 매핑 (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status)
        db.execute(
            text(
                "INSERT INTO product_ingredient ("
                "product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status"
                ") VALUES "
                "(101, 1, '정제수', 10, 'mapped'), "
                "(101, 2, '글리세린', 11, 'mapped'), "
                "(101, 3, '하이드록시프로필트라이모늄하이알루로네이트', 12, 'mapped'), "
                "(101, 4, '카프릴릭/카프릭트라이글리세라이드', 13, 'mapped'), "
                "(101, 5, '나이아신아마이드', 14, 'mapped'), "
                "(101, 6, '아데노신', 15, 'mapped'), "
                "(102, 1, '정제수', 10, 'mapped'), "
                "(102, 2, '부틸렌글라이콜', 16, 'mapped'), "
                "(102, 3, '병풀추출물', 17, 'mapped'), "
                "(102, 4, '세라마이드엔피', 18, 'mapped')"
            )
        )
        db.commit()


def test_two_product_comparison_renders_cleanly(member_client, db_session):
    """두 제품 비교 시 반응형 요약표 및 전체 비교표가 정상 렌더링되는지 확인."""
    seed_comparison_products(db_session)
    res = member_client.post('/compare', data={'base_product_id': 101, 'product_ids': 102}, follow_redirects=False)
    assert res.status_code == 303
    compare_url = res.headers['location']

    page = member_client.get(compare_url)
    assert page.status_code == 200

    html = page.text
    # 5개 탭 보존 확인
    assert html.count('class="tab-label"') == 5

    # 차이점, 기능성, 원료적 효능 섹션 확인
    assert '식약처 기능성 인정 여부' in html
    assert '차이점' in html
    assert '원료적 효능 성분' in html
    assert '전체 비교표' in html

    # 모바일 스크롤 힌트 및 아이콘 확인
    assert 'cc-mobile-scroll-hint' in html
    assert '표를 좌우로 밀어 제품별 내용을 확인해요.' in html

    # 제품 카드 A, B 배지 및 링크 확인
    assert 'cc-letter cc-letter-0' in html
    assert 'cc-letter cc-letter-1' in html


def test_three_product_comparison_with_long_and_missing_ingredients(member_client, db_session):
    """세 제품(긴 이름, 긴 성분, 결측 성분 포함) 비교 시 오버플로우 없이 전체 정보가 보존되는지 확인."""
    seed_comparison_products(db_session)
    res = member_client.post(
        '/compare',
        data={'base_product_id': 101, 'product_ids': [102, 103]},
        follow_redirects=False,
    )
    assert res.status_code == 303
    compare_url = res.headers['location']

    page = member_client.get(compare_url)
    assert page.status_code == 200

    html = page.text
    # 3개 제품 카드 렌더링 확인
    assert 'cc-letter cc-letter-0' in html
    assert 'cc-letter cc-letter-1' in html
    assert 'cc-letter cc-letter-2' in html

    # 긴 제품명 포함 확인
    assert '하이드록시프로필트라이모늄 수분 폭탄 고농축 리페어 앰플 크림' in html
    assert '더마바이오테크랩' in html

    # 긴 성분명 줄바꿈 대상 성분이 정상 표기되는지 확인 (임의 생략 없음)
    assert '하이드록시프로필트라이모늄하이알루로네이트' in html
    assert '카프릴릭/카프릭트라이글리세라이드' in html

    # 결측 성분 제품 안내 확인
    assert '전성분 정보가 없어요' in html

    # 성분 원래 순서 보존 확인 (정제수 -> 글리세린 -> 하이드록시프로필...)
    idx_water = html.find('정제수')
    idx_glycerin = html.find('글리세린')
    idx_hyal = html.find('하이드록시프로필트라이모늄하이알루로네이트')
    assert idx_water != -1 and idx_glycerin != -1 and idx_hyal != -1
    assert idx_water < idx_glycerin < idx_hyal


def test_comparison_css_responsive_rules_present():
    """CSS 파일에 420px 강제 너비가 제거되고 반응형 및 줄바꿈 규칙이 적용되었는지 검증."""
    with open('frontend/assets/css/comparison_cards.css', 'r', encoding='utf-8') as f:
        css = f.read()

    # 420px 고정 최소 너비 제거 확인 (min-width: 420px이 없어야 함)
    assert 'min-width: 420px' not in css
    assert '.cc-functional-table { width: 100%; min-width: 0;' in css

    # 성분명 및 셀 줄바꿈 규칙 적용 확인
    assert 'word-break: break-word' in css
    assert 'overflow-wrap: anywhere' in css

    # 360px 이하 소형 기기 최적화 룰 존재 확인
    assert '@media (max-width: 360px)' in css

    # responsive.css의 비교 화면 오버플로우 방지 확인
    with open('frontend/assets/css/responsive.css', 'r', encoding='utf-8') as f:
        resp_css = f.read()
    assert '.app-shell.screen-compare > .page { overflow-x: clip; }' in resp_css

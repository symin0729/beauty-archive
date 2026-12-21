"""홈 화면 헤더, 기능성 5축 밸런스 및 검색 결과 일치 배지 제거 검증 테스트."""
from sqlalchemy import text


def test_home_header_and_5_axis_balance_with_4_products(guest_client, db_session):
    """4개 제품 등록 시 기능성 5축 밸런스의 막대 비율(%)과 N개 수치 및 헤더 중앙 정렬 검증."""
    with db_session() as db:
        db.execute(text(
            "INSERT INTO evidence_source (source_id, source_name, source_type) VALUES (1, '식약처 고시', 'mfds_notice')"
        ))
        db.execute(text(
            "INSERT INTO ingredient (ingredient_id, standard_name, english_name) VALUES "
            "(1, '나이아신아마이드', 'Niacinamide'), "
            "(2, '아데노신', 'Adenosine'), "
            "(3, '판테놀', 'Panthenol'), "
            "(4, '세라마이드엔피', 'Ceramide NP'), "
            "(5, '징크옥사이드', 'Zinc Oxide')"
        ))
        # 4개 제품 (각기 다른 루틴 카테고리):
        # P1: 클렌저 - 미백 기능성 + 판테놀(장벽)
        # P2: 토너 - 미백 기능성 + 주름 기능성 + 세라마이드(장벽)
        # P3: 세럼 - 자외선차단 기능성 + 징크옥사이드 + 판테놀(장벽)
        # P4: 선케어 - 일반 보습 (기능성/여드름 없음)
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, functional_check_status, source_id, ingredients_raw) VALUES "
            "(1, 'G1', '미백 클렌저', '브랜드A', 'cleanser', 'registered', 1, '정제수, 나이아신아마이드, 판테놀'), "
            "(2, 'G2', '미백 주름 토너', '브랜드B', 'toner', 'registered', 1, '정제수, 나이아신아마이드, 아데노신, 세라마이드엔피'), "
            "(3, 'G3', '자외선 앰플', '브랜드C', 'ampoule', 'registered', 1, '정제수, 징크옥사이드, 판테놀'), "
            "(4, 'G4', '순한 선크림', '브랜드D', 'suncare', 'not_registered', 1, '정제수, 글리세린')"
        ))
        db.execute(text(
            "INSERT INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) VALUES "
            "(1, 1, '나이아신아마이드', 1, 'mapped'), "
            "(1, 2, '판테놀', 3, 'mapped'), "
            "(2, 1, '나이아신아마이드', 1, 'mapped'), "
            "(2, 2, '아데노신', 2, 'mapped'), "
            "(2, 3, '세라마이드엔피', 4, 'mapped'), "
            "(3, 1, '징크옥사이드', 5, 'mapped'), "
            "(3, 2, '판테놀', 3, 'mapped')"
        ))
        db.execute(text(
            "INSERT INTO functional_cosmetics_claim (product_id, functional_category_id, api_efficacy_text, is_estimated, mapping_status, verification_status, taxonomy_version) VALUES "
            "(1, 'FT01', '피부의 미백에 도움을 준다.', 0, 'mapped', 'verified', '1.0'), "
            "(2, 'FT01', '피부의 미백에 도움을 준다.', 0, 'mapped', 'verified', '1.0'), "
            "(2, 'FT02', '피부의 주름개선에 도움을 준다.', 0, 'mapped', 'verified', '1.0'), "
            "(3, 'FT03', '자외선으로부터 피부를 보호한다.', 0, 'mapped', 'verified', '1.0')"
        ))
        db.commit()

    # 화장대 메인 루틴에 4개 제품 등록
    for pid in [1, 2, 3, 4]:
        guest_client.post("/api/vanity", json={"product_id": pid, "routine_types": ["main"]})

    res = guest_client.get("/home")
    assert res.status_code == 200
    html = res.text

    # 1. 홈 헤더 우측 '오늘 루틴' 버튼 부재 및 중앙 정렬 구조 검증
    assert "home-top-routine-pill" not in html
    assert "오늘 루틴" not in html
    assert 'class="header-menu-btn"' in html
    assert 'class="header-tab-title"' in html
    assert 'class="brand-strip-actions"' in html

    # 2. 기능성 5축 밸런스 수치 및 막대 비율 검증 (총 4개 제품 기준)
    # 미백: 2개 (50%) -> 2개 라벨 & width: 50%
    # 주름: 1개 (25%) -> 1개 라벨 & width: 25%
    # 자외선: 1개 (25%) -> 1개 라벨 & width: 25%
    # 여드름: 0개 (0%) -> 0개 라벨 (count-zero) & bar-fill 부재
    # 장벽: 고시 기능성 FT05가 없으므로 성분만으로 추정하지 않아요.
    assert "기능성 5축 밸런스" in html
    assert "내 화장대 · 4개" in html

    # 미백
    assert 'bar-fill-whitening" style="width: 50%;"' in html
    assert '<span class="bento-bar-count count-active">2개</span>' in html

    # 주름
    assert 'bar-fill-wrinkle" style="width: 25%;"' in html
    assert '<span class="bento-bar-count count-active">1개</span>' in html

    # 자외선
    assert 'bar-fill-uv" style="width: 25%;"' in html
    assert '<span class="bento-bar-count count-active">1개</span>' in html

    # 여드름 (0개)
    assert 'bar-fill-acne' not in html
    assert '<span class="bento-bar-count count-zero">0개</span>' in html

    # 장벽
    assert 'bar-fill-barrier' not in html


def test_ac17_home_counts_registered_barrier_without_ingredient_guess(guest_client, db_session):
    """QA-02: 장벽 FT05와 여드름 FT04만 세고 성분명으로 가산하지 않아요."""
    with db_session() as db:
        db.execute(text("INSERT INTO product (product_id,goods_no,product_name,brand,category,functional_check_status,ingredients_raw) VALUES "
                        "(91,'qa91','고시 장벽 제품','QA','toner','registered','정제수'),"
                        "(92,'qa92','성분 표기 제품','QA','ampoule','not_registered','판테놀, 티트리')"))
        db.execute(text("INSERT INTO ingredient (ingredient_id,standard_name) VALUES (91,'판테놀'),(92,'티트리')"))
        db.execute(text("INSERT INTO product_ingredient VALUES (92,1,'판테놀',91,'mapped'),(92,2,'티트리',92,'mapped')"))
        db.execute(text("INSERT INTO functional_cosmetics_claim (product_id,functional_category_id,api_efficacy_text,is_estimated,mapping_status,verification_status,taxonomy_version) "
                        "VALUES (91,'FT05','피부장벽 기능 회복',0,'mapped','verified','1.0')"))
        db.commit()
    for pid in (91, 92):
        assert guest_client.post('/api/vanity', json={'product_id': pid, 'routine_types': ['day']}).status_code == 201
    html = guest_client.get('/home').text
    assert 'bar-fill-barrier" style="width: 50%;"' in html
    assert 'bar-fill-acne' not in html


def test_search_results_no_exact_match_badge(guest_client, db_session):
    """검색 결과에서 '검색 일치' 문구 및 배지가 노출되지 않는지 검증."""
    with db_session() as db:
        db.execute(text(
            "INSERT INTO evidence_source (source_id, source_name, source_type) VALUES (2, '올리브영', 'retailer_page')"
        ))
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, functional_check_status, source_id) VALUES "
            "(10, 'G10', '독도 토너', '라운드랩', 'toner', 'unconfirmed', 2), "
            "(11, 'G11', '독도 로션', '라운드랩', 'lotion/cream', 'unconfirmed', 2)"
        ))
        db.commit()

    search_res = guest_client.get("/search?purpose=explore&q=독도")
    assert search_res.status_code == 200
    s_html = search_res.text

    assert "독도 토너" in s_html
    assert "검색 일치" not in s_html
    assert "pill-exact-match" not in s_html

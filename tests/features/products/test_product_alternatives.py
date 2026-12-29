"""v2 D10: 대체 상품(다른 제품 찾아보기) 탐색 API 테스트 (planning/12_v2-mvp-scope.md D10)."""

import pytest
from sqlalchemy import text


@pytest.fixture
def setup_alternative_products(db_session):
    """대체 상품 탐색 테스트를 위한 다양한 제품과 성분/기능성 시드 데이터 준비."""
    with db_session() as db:
        # evidence_source 사전
        db.execute(text(
            "INSERT OR IGNORE INTO evidence_source (source_id, source_type, source_name, source_url) "
            "VALUES (1, 'mfds_notice', '식약처 고시', 'https://mfds.go.kr')"
        ))
        # function 사전
        db.execute(text(
            "INSERT OR IGNORE INTO function (function_id, function_name, taxonomy_version) "
            "VALUES ('FT01', '미백', '1.0'), ('FT02', '주름 개선', '1.0')"
        ))
        # ingredient 사전
        db.execute(text(
            "INSERT OR IGNORE INTO ingredient (ingredient_id, standard_name) "
            "VALUES (1, '정제수'), (2, '글리세린'), (23, '향료'), (50, '나이아신아마이드')"
        ))
        # allergen 사전
        db.execute(text(
            "INSERT OR IGNORE INTO allergen (allergen_id, allergen_name, match_names, source_id) "
            "VALUES (1, '리날룰', '리날룰', 1)"
        ))

        # 제품 등록 (카테고리, 가격 등)
        # 101: 기준 제품 (lotion/cream, 가격 20000, 미백 기능성 등록, 향료 있음)
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, clean_name, brand, category, price, functional_check_status, verification_status, ingredients_raw) "
            "VALUES (101, 'G101', '기준 시카 크림', '시카 크림', '더마랩', 'lotion/cream', 20000, 'registered', 'verified', '정제수, 글리세린, 향료')"
        ))
        db.execute(text(
            "INSERT INTO functional_cosmetics_claim (product_id, functional_category_id, api_efficacy_text, active_ingredient, is_estimated, mapping_status, verification_status, taxonomy_version, source_id) "
            "VALUES (101, 'FT01', '피부 미백에 도움을 줍니다.', '나이아신아마이드', 0, 'mapped', 'verified', '1.0', 1)"
        ))
        db.execute(text(
            "INSERT INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) "
            "VALUES (101, 1, '정제수', 1, 'mapped'), (101, 2, '글리세린', 2, 'mapped'), (101, 3, '향료', 23, 'mapped')"
        ))

        # 102: 대체 후보 1 (lotion/cream, 가격 15000, 미백 기능성, 무향료, 알레르기 유발 없음)
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, clean_name, brand, category, price, functional_check_status, verification_status, ingredients_raw) "
            "VALUES (102, 'G102', '수분 장벽 크림', '장벽 크림', '클린랩', 'lotion/cream', 15000, 'registered', 'verified', '정제수, 글리세린, 나이아신아마이드')"
        ))
        db.execute(text(
            "INSERT INTO functional_cosmetics_claim (product_id, functional_category_id, api_efficacy_text, active_ingredient, is_estimated, mapping_status, verification_status, taxonomy_version, source_id) "
            "VALUES (102, 'FT01', '피부 미백에 도움을 줍니다.', '나이아신아마이드', 0, 'mapped', 'verified', '1.0', 1)"
        ))
        db.execute(text(
            "INSERT INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) "
            "VALUES (102, 1, '정제수', 1, 'mapped'), (102, 2, '글리세린', 2, 'mapped'), (102, 3, '나이아신아마이드', 50, 'mapped')"
        ))

        # 103: 대체 후보 2 (lotion/cream, 가격 30000, 주름개선 기능성, 향료 있음, 알레르기 유발 성분 있음)
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, clean_name, brand, category, price, functional_check_status, verification_status, ingredients_raw) "
            "VALUES (103, 'G103', '리치 안티에이징 크림', '안티에이징 크림', '프리미엄', 'lotion/cream', 30000, 'registered', 'verified', '정제수, 글리세린, 리날룰, 향료')"
        ))
        db.execute(text(
            "INSERT INTO functional_cosmetics_claim (product_id, functional_category_id, api_efficacy_text, active_ingredient, is_estimated, mapping_status, verification_status, taxonomy_version, source_id) "
            "VALUES (103, 'FT02', '피부 주름 개선에 도움을 줍니다.', '아데노신', 0, 'mapped', 'verified', '1.0', 1)"
        ))
        db.execute(text(
            "INSERT INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) "
            "VALUES (103, 1, '정제수', 1, 'mapped'), (103, 2, '글리세린', 2, 'mapped'), (103, 3, '리날룰', NULL, 'unconfirmed'), (103, 4, '향료', 23, 'mapped')"
        ))
        db.execute(text(
            "INSERT INTO product_allergen (product_id, allergen_id, raw_ingredient_name) "
            "VALUES (103, 1, '리날룰')"
        ))

        # 104: 다른 카테고리 (toner, 가격 18000)
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, clean_name, brand, category, price, functional_check_status, verification_status, ingredients_raw) "
            "VALUES (104, 'G104', '진정 토너', '진정 토너', '클린랩', 'toner', 18000, 'not_registered', 'verified', '정제수')"
        ))
        db.commit()


def test_alternatives_not_found(client):
    """존재하지 않는 제품 번호로 대체 상품 조회 시 404 반환."""
    resp = client.get("/api/products/9999/alternatives")
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "PRODUCT_NOT_FOUND"


def test_alternatives_default_category(client, setup_alternative_products):
    """기본 조회 시 기준 제품의 카테고리(lotion/cream)와 일치하며, 기준 제품 자신은 제외됨."""
    resp = client.get("/api/products/101/alternatives")
    assert resp.status_code == 200
    data = resp.json()

    assert data["base_product"]["product_id"] == 101
    assert data["applied_conditions"]["category"] == "lotion/cream"

    # 101은 제외되고, 같은 lotion/cream인 102, 103만 조회되어야 함
    item_ids = [item["product_id"] for item in data["items"]]
    assert 101 not in item_ids
    assert 102 in item_ids
    assert 103 in item_ids
    assert 104 not in item_ids  # toner는 제외
    assert data["total"] == 2


def test_alternatives_category_override(client, setup_alternative_products):
    """카테고리를 명시적으로 변경하여 조회할 수 있음."""
    resp = client.get("/api/products/101/alternatives?category=toner")
    assert resp.status_code == 200
    data = resp.json()

    assert data["applied_conditions"]["category"] == "toner"
    item_ids = [item["product_id"] for item in data["items"]]
    assert item_ids == [104]
    assert data["total"] == 1


def test_alternatives_functional_filter(client, setup_alternative_products):
    """특정 기능성 고시 태그(FT01: 미백)로 필터링."""
    resp = client.get("/api/products/101/alternatives?functional=FT01")
    assert resp.status_code == 200
    data = resp.json()

    assert data["applied_conditions"]["functional"] == "FT01"
    item_ids = [item["product_id"] for item in data["items"]]
    assert item_ids == [102]
    assert 103 not in item_ids  # 103은 FT02(주름)


def test_alternatives_same_functional(client, setup_alternative_products):
    """same_functional=true 옵션 시 기준 제품의 주 기능성(FT01)을 자동 적용."""
    resp = client.get("/api/products/101/alternatives?same_functional=true")
    assert resp.status_code == 200
    data = resp.json()

    assert data["applied_conditions"]["functional"] == "FT01"
    item_ids = [item["product_id"] for item in data["items"]]
    assert item_ids == [102]


def test_alternatives_fragrance_and_allergen_free(client, setup_alternative_products):
    """향료 배제(fragrance_free) 및 알레르기 배제(allergen_free) 조건 적용."""
    # 1. 알레르기 배제: 103(리날룰 포함) 제외 -> 102만 남음
    resp = client.get("/api/products/101/alternatives?allergen_free=true")
    assert resp.status_code == 200
    data = resp.json()
    assert [i["product_id"] for i in data["items"]] == [102]

    # 2. 향료 배제: 103(향료 포함) 제외 -> 102만 남음
    resp = client.get("/api/products/101/alternatives?fragrance_free=true")
    assert resp.status_code == 200
    data = resp.json()
    assert [i["product_id"] for i in data["items"]] == [102]


def test_alternatives_price_range_and_sort(client, setup_alternative_products):
    """가격대 필터 및 가격 정렬."""
    # max_price 20000 이하: 102 (15000)만
    resp = client.get("/api/products/101/alternatives?max_price=20000")
    assert resp.status_code == 200
    assert [i["product_id"] for i in resp.json()["items"]] == [102]

    # sort=price_desc: 103(30000)이 102(15000)보다 먼저 나와야 함
    resp = client.get("/api/products/101/alternatives?sort=price_desc")
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) == 2
    assert items[0]["product_id"] == 103
    assert items[1]["product_id"] == 102

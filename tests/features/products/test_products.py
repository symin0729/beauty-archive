"""카드 4 제품 검색: 4-1·4-2 JSON API, /search 화면 주소 (API 명세서 3-3·4-1·4-2·5장)."""

from pathlib import Path

import pytest
from sqlalchemy import text

from backend.features.products.ingredient_text import split_ingredients, strip_marks
from backend.features.products.service import functional_ingredient_names


@pytest.fixture
def products(db_session):
    """데이터 약속 v0.6 모양의 가짜 제품 몇 개."""
    with db_session() as db:
        db.execute(text(
            "INSERT INTO evidence_source (source_id, source_name, source_url, source_type, accessed_at) VALUES "
            "(1, '식약처 API', NULL, 'mfds_api', '2026-12-08'), (3, '알레르기 고시', NULL, 'mfds_notice', NULL), "
            "(4, '올리브영', 'https://www.oliveyoung.co.kr', 'retailer_page', NULL)"
        ))
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, ingredients_raw, "
            "functional_check_status, functional_checked_at, verification_status, source_id, product_version) VALUES "
            "(8, 'G8', '독도 토너', '라운드랩', 'toner', '정제수, 1,2-헥산다이올, 리날룰(0.01%), 향료', 'registered', '2026-12-08', 'verified', 4, '2026-12-10'), "
            "(15, 'G15', '자작나무 수분 크림', '라운드랩', 'lotion/cream', '정제수, 글리세린', 'not_registered', '2026-12-08', 'verified', 4, '2026-12-10'), "
            "(310, 'G310', '어성초 토너', '아누아', 'toner', NULL, 'unconfirmed', NULL, 'manual_review', 4, '2026-12-10'), "
            "(500, 'G500', '100%_퓨어 앰플', '브랜드C', 'ampoule', '조합향료', 'not_registered', '2026-12-08', 'verified', 4, '2026-12-10')"
        ))
        db.execute(text("INSERT INTO ingredient (ingredient_id, standard_name) VALUES (1, '정제수'), (2, '1,2-헥산다이올'), (3, '리날룰')"))
        db.execute(text(
            "INSERT INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) VALUES "
            "(8, 1, '정제수', 1, 'mapped'), (8, 2, '1,2-헥산다이올', 2, 'mapped'), (8, 3, '리날룰(0.01%)', 3, 'mapped'), (8, 4, '향료', NULL, 'unconfirmed')"
        ))
        db.execute(text(
            "INSERT INTO functional_cosmetics_claim (product_id, functional_category_id, api_efficacy_text, registration_status, "
            "active_ingredient, is_estimated, source_id, mapping_status, verification_status, taxonomy_version) VALUES "
            "(8, 'FT02', '주름 개선', NULL, '아데노신|나이아신아마이드', 1, 1, 'mapped', 'verified', '1.0')"
        ))
        db.execute(text("INSERT INTO allergen (allergen_id, allergen_name, match_names, source_id) VALUES (17, '리날룰', '리날룰', 3)"))
        db.execute(text("INSERT INTO product_allergen (product_id, allergen_id, raw_ingredient_name) VALUES (8, 17, '리날룰(0.01%)')"))
        db.commit()


# ── 전성분 나누기 (데이터 약속 4-1, 4-4) ───────────────────


def test_split_keeps_numbers_and_parens():
    raw = "정제수, 1,2-헥산다이올, 나이아신아마이드(5,000ppm), [타입]추출물"
    assert split_ingredients(raw) == ["정제수", "1,2-헥산다이올", "나이아신아마이드(5,000ppm)", "[타입]추출물"]
    assert split_ingredients(None) == [] and split_ingredients("") == []


def test_strip_marks():
    assert strip_marks("리날룰(0.01%)") == "리날룰"
    assert strip_marks("향료*") == "향료"
    assert strip_marks("글라이콜릭애씨드(7%)+") == "글라이콜릭애씨드"


# ── 4-1 검색 ─────────────────────────────────────────────


def test_search_by_brand_or_name(client, products):
    body = client.get("/api/products", params={"q": "라운드랩"}).json()
    assert body["total"] == 2 and body["page"] == 1 and body["size"] == 20
    assert {i["product_id"] for i in body["items"]} == {8, 15}
    assert set(body["items"][0]) == {"product_id", "product_name", "clean_name", "brand", "category", "volume", "price", "image_url", "verification_status"}
    assert client.get("/api/products", params={"q": "토너"}).json()["total"] == 2


def test_search_all_words_must_match(client, products):
    assert [i["product_id"] for i in client.get("/api/products", params={"q": "라운드랩 토너"}).json()["items"]] == [8]


def test_search_special_chars_are_plain_text(client, products):
    assert client.get("/api/products", params={"q": "100%_"}).json()["total"] == 1
    assert client.get("/api/products", params={"q": "%"}).json()["total"] == 1  # 모든 제품이 아님


def test_search_filters_and_paging(client, products):
    assert client.get("/api/products", params={"category": "toner"}).json()["total"] == 2
    assert client.get("/api/products", params={"brand": "아누아"}).json()["total"] == 1
    body = client.get("/api/products", params={"size": 2, "page": 2}).json()
    assert body["total"] == 4 and len(body["items"]) == 2


def test_search_no_result_is_not_error(client, products):
    res = client.get("/api/products", params={"q": "없는제품"})
    assert res.status_code == 200 and res.json()["items"] == [] and res.json()["total"] == 0


def test_search_size_limit(client, products):
    res = client.get("/api/products", params={"size": 51})
    assert res.status_code == 422 and res.json()["error"]["code"] == "INVALID_REQUEST"


# ── 4-2 ProductFacts ─────────────────────────────────────


def test_product_facts(client, products):
    body = client.get("/api/products/8").json()
    assert body["product"]["product_name"] == "독도 토너"
    assert [i["raw_ingredient_name"] for i in body["ingredients"]] == ["정제수", "1,2-헥산다이올", "리날룰(0.01%)", "향료"]
    assert body["ingredients"][3]["mapping_status"] == "unconfirmed"
    tag = body["functional_tags"][0]
    assert tag["function_id"] == "FT02" and tag["ingredient_names"] == ["나이아신아마이드", "아데노신"]  # 가나다순
    assert tag["is_estimated"] is True
    assert body["allergens"] == [{"allergen_id": 17, "allergen_name": "리날룰", "raw_ingredient_name": "리날룰(0.01%)"}]
    assert body["fragrance_status"] == "listed"
    assert body["general_tags"] == []  # v3.0: 전성분은 있지만 태그 B 성분 없음
    assert body["source"] == {"source_url": "https://www.oliveyoung.co.kr", "accessed_at": None}
    assert body["in_vanity"] is False


def test_blank_active_ingredient_shows_tag_only(client, products, db_session):
    """J-5: 인정 성분을 확인할 수 없어 빈칸인 줄은 태그만. 성분명 [], 추정 표시 끔."""
    with db_session() as db:
        db.execute(text(
            "INSERT INTO functional_cosmetics_claim (product_id, functional_category_id, api_efficacy_text, registration_status, "
            "active_ingredient, is_estimated, source_id, mapping_status, verification_status, taxonomy_version) VALUES "
            "(8, 'FT01', '미백', NULL, '', 1, 1, 'mapped', 'not_reviewed', '1.0')"
        ))
        db.commit()
    tags = {t["function_id"]: t for t in client.get("/api/products/8").json()["functional_tags"]}
    assert tags["FT01"]["ingredient_names"] == [] and tags["FT01"]["is_estimated"] is False
    assert tags["FT02"]["is_estimated"] is True  # 성분이 있는 줄은 그대로


def test_facts_without_ingredients(client, products):
    body = client.get("/api/products/310").json()
    assert body["ingredients_raw"] is None and body["ingredients"] == [] and body["allergens"] == []
    assert body["fragrance_status"] == "unknown"
    assert body["functional_tags"] == []


def test_facts_without_mapping_still_lists_ingredients(client, products):
    body = client.get("/api/products/15").json()
    assert [i["mapping_status"] for i in body["ingredients"]] == ["unconfirmed", "unconfirmed"]
    assert body["fragrance_status"] == "not_listed"
    # 성분 연결이 없는 제품은 원문이 정확히 "향료"일 때만 (예전 규칙). 조합향료는 연결이 있어야 listed
    assert client.get("/api/products/500").json()["fragrance_status"] == "not_listed"


def test_fragrance_by_standard_ingredient(client, products, db_session):
    """결정표 J4 c: 표준 성분 `향료`(23번)에 연결된 성분이 있으면 listed, 이름은 원문 그대로·원문 순서."""
    with db_session() as db:
        db.execute(text("INSERT INTO ingredient (ingredient_id, standard_name) VALUES (23, '향료')"))
        db.execute(text(
            "INSERT INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) "
            "VALUES (500, 1, '조합향료', 23, 'mapped')"
        ))
        db.commit()
    body = client.get("/api/products/500").json()
    assert body["fragrance_status"] == "listed" and body["fragrance_names"] == ["조합향료"]
    assert client.get("/api/products/8").json()["fragrance_names"] == ["향료"]  # 미연결이지만 원문이 "향료"
    assert client.get("/api/products/15").json()["fragrance_names"] == []
    assert client.get("/api/products/310").json()["fragrance_names"] == []  # 전성분 없음


def test_oil_ingredients_four_rows(client, products, db_session):
    """v2.4 J-6: 오일류 4줄, 종류별 원문 이름·전성분 원문 순서. 전성분이 없으면 null."""
    with db_session() as db:
        db.execute(text("INSERT INTO evidence_source (source_id, source_name, source_type) VALUES (7, 'KCIA', 'manual')"))
        db.execute(text("INSERT INTO ingredient (ingredient_id, standard_name) VALUES (37, '스쿠알란'), (60, '다이메티콘'), (70, '라벤더오일')"))
        db.execute(text(
            "INSERT INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) VALUES "
            "(15, 3, '라벤더오일', 70, 'mapped'), (15, 4, '다이메티콘', 60, 'mapped'), (15, 5, '스쿠알란', 37, 'mapped')"
        ))
        db.execute(text("INSERT INTO ingredient_oil_type (ingredient_id, oil_type, source_id) VALUES (37, 'oil', 7), (60, 'silicone', 7), (70, 'essential_oil', 7)"))
        db.execute(text(
            "INSERT INTO product_oil_ingredient (product_id, oil_type, ingredient_id, raw_ingredient_name) VALUES "
            "(15, 'silicone', 60, '다이메티콘'), (15, 'oil', 37, '스쿠알란'), (15, 'essential_oil', 70, '라벤더오일')"
        ))
        db.commit()
    assert client.get("/api/products/15").json()["oil_ingredients"] == {
        "oil": ["스쿠알란"], "essential_oil": ["라벤더오일"], "silicone": ["다이메티콘"], "solubilizer": []}
    assert client.get("/api/products/8").json()["oil_ingredients"] == {
        "oil": [], "essential_oil": [], "silicone": [], "solubilizer": []}  # 전성분은 있지만 오일류 없음
    assert client.get("/api/products/310").json()["oil_ingredients"] is None  # 전성분 없음


def test_functional_tag_report_no_spf_pa(client, products, db_session):
    """v3.1 J-2 ⑦: 식약처 번호(여러 개면 목록)·SPF·PA를 기능성 태그에 그대로. 없으면 []·null."""
    with db_session() as db:
        db.execute(text("UPDATE functional_cosmetics_claim SET mfds_report_no = '2025015075|2026033308' WHERE product_id = 8"))
        db.execute(text(
            "INSERT INTO functional_cosmetics_claim (product_id, functional_category_id, api_efficacy_text, registration_status, "
            "active_ingredient, is_estimated, source_id, mapping_status, verification_status, taxonomy_version, mfds_report_no, spf, pa) VALUES "
            "(8, 'FT03', '자외선 차단', 'reported', NULL, 0, 1, 'mapped', 'verified', '1.0', '2026006149', '50+', '++++')"
        ))
        db.commit()
    tags = {t["function_id"]: t for t in client.get("/api/products/8").json()["functional_tags"]}
    assert tags["FT02"]["mfds_report_nos"] == ["2025015075", "2026033308"] and tags["FT02"]["spf"] is None and tags["FT02"]["pa"] is None
    assert tags["FT03"]["mfds_report_nos"] == ["2026006149"] and tags["FT03"]["spf"] == "50+" and tags["FT03"]["pa"] == "++++"


def test_general_tags_verified_only(client, products, db_session):
    """v3.0 태그 B (M11): verified 성분-태그만, 태그 번호 → 전성분 원문 순서, 원문 이름. 전성분이 없으면 null."""
    with db_session() as db:
        db.execute(text("INSERT INTO evidence_source (source_id, source_name, source_type) VALUES (8, '문헌', 'literature')"))
        db.execute(text("INSERT INTO ingredient (ingredient_id, standard_name) VALUES (6, '소듐하이알루로네이트'), (12, '판테놀'), (40, '병풀추출물')"))
        db.execute(text(
            "INSERT INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) VALUES "
            "(15, 3, '판테놀', 12, 'mapped'), (15, 4, '소듐하이알루로네이트(1%)', 6, 'mapped'), (15, 5, '병풀추출물', 40, 'mapped')"
        ))
        db.execute(text(
            "INSERT INTO ingredient_function (ingredient_id, function_id, evidence_summary, source_id, verification_status) VALUES "
            "(6, 'GT01', '히알루론산 근거', 8, 'verified'), (12, 'GT01', '판테놀 보습 근거', 8, 'verified'), "
            "(12, 'GT02', '판테놀 장벽 근거', 8, 'verified'), "
            "(40, 'GT03', '[근거 약함] 근거', 8, 'rejected')"
        ))
        db.execute(text(
            "INSERT INTO product_general_tag (product_id, function_id, ingredient_id, raw_ingredient_name) VALUES "
            "(15, 'GT01', 6, '소듐하이알루로네이트(1%)'), (15, 'GT01', 12, '판테놀'), (15, 'GT02', 12, '판테놀'), "
            "(15, 'GT03', 40, '병풀추출물')"
        ))
        db.commit()
    assert client.get("/api/products/15").json()["general_tags"] == [
        {"function_id": "GT01", "function_name": "보습", "ingredient_names": ["판테놀", "소듐하이알루로네이트(1%)"],
         "evidences": [
             {"raw_ingredient_name": "판테놀", "evidence_summary": "판테놀 보습 근거"},
             {"raw_ingredient_name": "소듐하이알루로네이트(1%)", "evidence_summary": "히알루론산 근거"},
         ]},
        {"function_id": "GT02", "function_name": "피부장벽", "ingredient_names": ["판테놀"],
         "evidences": [{"raw_ingredient_name": "판테놀", "evidence_summary": "판테놀 장벽 근거"}]},
    ]  # GT03 진정은 rejected라 근거도 안 보임 (v3.4: 태그마다 같은 성분이라도 그 태그의 근거)
    assert client.get("/api/products/310").json()["general_tags"] is None  # 전성분 없음


def test_functional_ingredient_flag(client, products, db_session):
    """비교 표 🟣: 식약처 기능성 데이터 주성분 칸에 나온 성분(표준 이름)이면 true, 그 밖·미연결은 false."""
    with db_session() as db:
        db.execute(text("INSERT INTO ingredient (ingredient_id, standard_name) VALUES (7, '나이아신아마이드')"))
        db.execute(text(
            "INSERT INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) "
            "VALUES (8, 5, '나이아신아마이드(5%)', 7, 'mapped')"
        ))
        db.commit()
    flags = {i["raw_ingredient_name"]: i["is_functional_ingredient"] for i in client.get("/api/products/8").json()["ingredients"]}
    assert flags == {"정제수": False, "1,2-헥산다이올": False, "리날룰(0.01%)": False, "향료": False, "나이아신아마이드(5%)": True}


def test_functional_ingredient_names_from_data(products, db_session):
    """12-14: 기능성 고시 성분 목록은 주성분 칸에서 만든다. 띄어쓰기 무시, 다른 표기(식약처 표기는 사전 aliases, 12-15 M-22), 취소(rejected) 줄은 뺌."""
    with db_session() as db:
        db.execute(text(
            "INSERT INTO ingredient (ingredient_id, standard_name, aliases) VALUES "
            "(134, '디에칠아미노하이드록시벤조일헥실벤조에이트', NULL), (121, '3-O-에틸아스코빅애씨드', '3-O-에칠아스코베이트'), "
            "(50, '에칠헥실트리아존', NULL), (51, '옥토크릴렌', NULL), (52, '호모살레이트', '호모살리실레이트')"
        ))
        db.execute(text(
            "INSERT INTO functional_cosmetics_claim (product_id, functional_category_id, api_efficacy_text, active_ingredient, "
            "is_estimated, source_id, mapping_status, verification_status, taxonomy_version) VALUES "
            "(15, 'FT03', '자외선 차단', '디에칠아미노하이드록시벤조일헥실 벤조에이트|3-O-에칠아스코베이트|호모살리실레이트', 0, 1, 'mapped', 'verified', '1.0'), "
            "(500, 'FT03', '자외선 차단', '옥토크릴렌', 0, 1, 'mapped', 'rejected', '1.0')"
        ))
        db.commit()
        names = functional_ingredient_names(db)
    # 아데노신·나이아신아마이드(제품 8 주성분)는 이 가짜 성분 사전에 없어서 빠짐. 에칠헥실트리아존은 주성분 칸에 없어서 빠짐
    assert names == {"디에칠아미노하이드록시벤조일헥실벤조에이트", "3-O-에틸아스코빅애씨드", "호모살레이트"}


def test_unknown_product(client, products):
    res = client.get("/api/products/9999")
    assert res.status_code == 404 and res.json()["error"]["code"] == "PRODUCT_NOT_FOUND"


def test_in_vanity(guest_client, db_session, products):
    with db_session() as db:
        uid = db.execute(text("SELECT MAX(user_id) FROM app_user")).scalar_one()
        db.execute(text("INSERT INTO user_vanity_product (user_id, product_id, added_at) VALUES (:u, 8, 'now')"), {"u": uid})
        db.commit()
    assert guest_client.get("/api/products/8").json()["in_vanity"] is True


# ── /search 화면 주소 ─────────────────────────────────────


def test_search_result_images_fill_square_cards():
    css = Path("frontend/assets/css/app.css").read_text(encoding="utf-8")

    assert "aspect-ratio: 1 / 1;" in css
    assert "object-fit: cover;" in css
    assert "padding: 0;" in css
    assert "border: none;" in css
    assert "min-height: 2.7em;" in css
    assert ".grid-card-action" in css


def test_search_page_needs_user(client, products):
    res = client.get("/search", follow_redirects=False)
    assert res.status_code == 303 and res.headers["location"] == "/"


@pytest.fixture
def seen(monkeypatch):
    """화면 주소가 템플릿에 넘긴 값을 그대로 잡아 둔다 (API 명세서 5-2 확인용)."""
    from fastapi.responses import HTMLResponse

    from backend.features.products import pages

    box = {}

    def fake_render(request, template, context, status_code=200):
        box.update(template=template, context=context)
        return HTMLResponse("ok", status_code=status_code)

    monkeypatch.setattr(pages, "render", fake_render)
    return box


def test_search_page_vanity(guest_client, db_session, products, seen):
    with db_session() as db:
        uid = db.execute(text("SELECT MAX(user_id) FROM app_user")).scalar_one()
        db.execute(text("INSERT INTO user_vanity_product (user_id, product_id, added_at) VALUES (:u, 8, 'now')"), {"u": uid})
        db.commit()
    assert guest_client.get("/search", params={"purpose": "vanity", "q": "라운드랩"}).status_code == 200
    ctx = seen["context"]
    assert seen["template"] == "features/products/search.html"
    assert ctx["purpose"] == "vanity" and ctx["total"] == 2 and ctx["q"] == "라운드랩"
    assert ctx["vanity_product_ids"] == [8]  # "이미 내 화장대에 있어요"
    assert ctx["has_more"] is False


def test_search_page_paging(guest_client, products, seen, monkeypatch):
    from backend.features.products import service

    monkeypatch.setattr(service, "DEFAULT_SIZE", 1)
    guest_client.get("/search", params={"purpose": "vanity", "q": "토너"})
    assert seen["context"]["has_more"] is True
    assert seen["context"]["next_page_url"] == "/search?purpose=vanity&q=%ED%86%A0%EB%84%88&page=2"


def test_search_page_compare_flow(guest_client, products, seen):
    guest_client.get("/search", params={"q": "토너"})  # purpose 없음 → compare
    ctx = seen["context"]
    assert ctx["purpose"] == "compare" and ctx["base_product"] is None and ctx["compare_ready"] is False
    assert ctx["action_urls"][8] == "/search?purpose=compare&q=%ED%86%A0%EB%84%88&base_product_id=8"  # 기준으로 지정

    # 기준 8 + 담기 15 (같은 번호·기준 번호를 또 보내도 한 번만)
    guest_client.get("/search", params=[("q", ""), ("base_product_id", 8), ("product_ids", 15), ("product_ids", 15), ("product_ids", 8)])
    ctx = seen["context"]
    assert ctx["base_product"]["product_id"] == 8
    assert [p["product_id"] for p in ctx["compare_products"]] == [15]
    assert ctx["compare_ready"] is True and ctx["can_add"] is True
    assert 8 not in ctx["action_urls"] and 15 not in ctx["action_urls"]  # 이미 담은 제품은 버튼 없음
    assert ctx["action_urls"] == {}  # 검색어가 없어도 비교 선택은 남고 전체 제품은 나열하지 않음
    assert ctx["remove_urls"] == {8: "/search?purpose=compare&base_product_id=15", 15: "/search?purpose=compare&base_product_id=8"}


def test_search_page_compare_full(guest_client, products, seen):
    guest_client.get("/search", params=[("base_product_id", 8), ("product_ids", 15), ("product_ids", 310), ("product_ids", 500)])
    ctx = seen["context"]
    assert [p["product_id"] for p in ctx["compare_products"]] == [15, 310]  # 기준 포함 3개까지만
    assert ctx["can_add"] is False and ctx["action_urls"] == {}


def test_search_page_replace_filters_category(guest_client, products, seen):
    guest_client.get("/search", params={"purpose": "replace", "q": "토너", "category": "toner", "routine_type": "main"})
    ctx = seen["context"]
    assert ctx["total"] == 2 and ctx["category"] == "toner" and ctx["routine_type"] == "main"


# ── 홈·제품 상세 화면 주소 (H-6) ───────────────────────────


def test_home_needs_user(client, products):
    res = client.get("/home", follow_redirects=False)
    assert res.status_code == 303 and res.headers["location"] == "/"


def test_home_page(guest_client, db_session, products, seen):
    with db_session() as db:
        uid = db.execute(text("SELECT MAX(user_id) FROM app_user")).scalar_one()
        db.execute(text("INSERT INTO user_vanity_product (user_id, product_id, added_at) VALUES (:u, 8, 'now')"), {"u": uid})
        db.commit()
    assert guest_client.get("/home").status_code == 200
    ctx = seen["context"]
    assert seen["template"] == "features/home/home.html"
    assert ctx["vanity_count"] == 1
    assert ctx["has_products"] is True


def test_home_page_renders(guest_client, products):
    # 홈 화면은 제품 비교 및 루틴 허브로 구성되며, 미구현 다이어리는 노출하지 않음
    html = guest_client.get("/home").text
    assert "사기 전에" in html
    assert "내 제품과 비교해 보세요" in html
    assert 'href="/search?purpose=compare' in html
    assert "오늘의 다이어리" not in html
    assert "메인 루틴" in html

    # 기존 제품 둘러보기 및 성분 아카이브는 탐색 탭(/explore 또는 /search?purpose=explore)으로 분리 이관됨
    explore_html = guest_client.get("/explore").text
    assert "성분 아카이브" in explore_html and "제품 둘러보기" in explore_html


def test_product_detail_page(guest_client, products, seen):
    assert guest_client.get("/products/8").status_code == 200
    ctx = seen["context"]
    assert seen["template"] == "features/products/detail.html"
    assert ctx["product"]["product"]["product_name"] == "독도 토너"
    assert ctx["in_vanity"] is False and ctx["back_url"] == "/search?purpose=explore"


def test_product_detail_page_renders(guest_client, products):
    html = guest_client.get("/products/8").text
    assert "독도 토너" in html and "리날룰" in html


def test_product_detail_not_registered_and_empty_allergen(guest_client, products):
    html = guest_client.get("/products/15").text
    assert "자작나무 수분 크림" in html
    assert "보고·심사 내역 없음 (2026-12-08 기준)" in html
    assert "전성분 표기상 식약처 고시 알레르기 유발 성분이 확인되지 않았어요" in html
    assert "검토된 원료적 효능 성분이 없어요." in html
    assert "pill-track-b" not in html
    assert "track-b-chips" not in html


def test_product_detail_null_ingredients(guest_client, products):
    html = guest_client.get("/products/310").text
    assert "어성초 토너" in html
    assert "전성분 정보가 없어 확인할 수 없어요." in html
    assert "pill-track-b" not in html
    assert "track-b-chips" not in html


def test_product_detail_with_track_b_general_tags(guest_client, db_session, products):
    with db_session() as db:
        db.execute(text("INSERT OR IGNORE INTO function (function_id, function_name, taxonomy_version) VALUES ('GT01', '보습', '1.0'), ('GT03', '진정', '1.0')"))
        db.execute(text("INSERT OR REPLACE INTO ingredient_function (ingredient_id, function_id, evidence_summary, source_id, verification_status, reviewed_at) VALUES (1, 'GT01', '보습 근거', 1, 'verified', '2026-12-13'), (2, 'GT03', '진정 근거', 1, 'verified', '2026-12-13')"))
        db.execute(text("INSERT INTO product_general_tag (product_id, function_id, ingredient_id, raw_ingredient_name) VALUES (8, 'GT01', 1, '정제수'), (8, 'GT03', 2, '1,2-헥산다이올')"))
        db.commit()

    html = guest_client.get("/products/8").text
    assert "독도 토너" in html
    assert "문헌 근거" in html
    assert "track-b-chip" in html
    assert "보습" in html
    assert "진정" in html
    assert "정제수" in html
    assert "1,2-헥산다이올" in html
    assert "보습 관련 연구가 있는 성분" in html


def test_product_detail_unknown_is_404(guest_client, products):
    assert guest_client.get("/products/9999").status_code == 404


def test_product_detail_ingredient_bottom_sheet(guest_client, products):
    """제품 상세에서 매핑된 성분 탭 시 바텀시트 연동 마크업 및 데이터 속성이 올바르게 렌더링되는지 검증."""
    res = guest_client.get("/products/8")
    assert res.status_code == 200
    html = res.text
    # 바텀시트 컨테이너 확인
    assert 'id="ingredient-sheet-overlay"' in html
    assert 'id="sheet-detail-link"' in html
    assert 'id="sheet-ingredient-name"' in html
    assert 'class="ingredient-sheet-handle"' in html
    # 매핑된 성분(정제수: ingredient_id=1)과 미매핑 성분(향료: ingredient_id="") 확인
    assert 'data-ingredient-id="1"' in html
    assert 'is-mapped' in html
    assert 'is-unmapped' in html
    assert 'ingredient-more-chevron' in html


def test_product_detail_needs_user(client, products):
    res = client.get("/products/8", follow_redirects=False)
    assert res.status_code == 303 and res.headers["location"] == "/"


def test_search_page_explore(guest_client, db_session, products, seen):
    with db_session() as db:
        uid = db.execute(text("SELECT MAX(user_id) FROM app_user")).scalar_one()
        db.execute(text("INSERT INTO user_vanity_product (user_id, product_id, added_at) VALUES (:u, 8, 'now')"), {"u": uid})
        db.commit()
    guest_client.get("/search", params={"purpose": "explore", "q": "토너"})
    ctx = seen["context"]
    assert ctx["purpose"] == "explore"  # compare로 바뀌지 않음
    assert ctx["vanity_product_ids"] == [8]
    assert "action_urls" not in ctx


def test_clean_name_is_shared_by_search_and_detail(client, products, db_session):
    """판촉 원문과 순수 상품명이 각각 검색·상세에 전달된다."""
    with db_session() as db:
        db.execute(text("UPDATE product SET product_name = '[기획] 독도 토너 200ml', clean_name = '독도 토너' WHERE product_id = 8"))
        db.commit()
    item = client.get('/api/products', params={'q': '독도'}).json()['items'][0]
    detail = client.get('/api/products/8').json()['product']
    assert item['product_name'] == detail['product_name'] == '[기획] 독도 토너 200ml'
    assert item['clean_name'] == detail['clean_name'] == '독도 토너'


def test_old_product_summary_without_clean_name():
    """이전 분석·비교 기록은 새 필드 없이도 열 수 있다."""
    from backend.features.products.schemas import ProductSummary

    summary = ProductSummary(product_id=1, product_name='예전 토너', brand='테스트',
                             category='toner', volume=None, image_url=None, verification_status=None)
    assert summary.clean_name is None


def test_detail_compare_preserves_selection(guest_client, products, seen):
    from urllib.parse import parse_qs, urlsplit

    for selected, product_id, expected in [
        ('base_product_id=8', 15, [8, 15]),
        ('base_product_id=8&product_ids=15', 310, [8, 15, 310]),
        ('base_product_id=8&product_ids=15', 15, [8, 15]),
        ('base_product_id=8&product_ids=15&product_ids=310', 500, [8, 15, 310]),
    ]:
        response = guest_client.get(f'/products/{product_id}', params={
            'back_url': '/search?purpose=compare&from=compare-builder&q=크림&' + selected,
        })
        assert response.status_code == 200
        query = parse_qs(urlsplit(seen['context']['compare_url']).query)
        assert query['base_product_id'] == [str(expected[0])]
        assert query.get('product_ids', []) == list(map(str, expected[1:]))
        assert query['from'] == ['compare-builder']
        assert query['q'] == ['크림']


def test_detail_compare_starts_from_explore(guest_client, products, seen):
    guest_client.get('/products/15', params={'back_url': '/search?purpose=explore'})
    assert seen['context']['compare_url'] == '/search?purpose=compare&base_product_id=15'


def test_compare_remove_only_selected_product(guest_client, products, seen):
    for removed, expected in [(8, [15, 310]), (15, [8, 310]), (310, [8, 15])]:
        guest_client.get('/search', params=[('purpose', 'compare'), ('from', 'compare-builder'),
            ('q', '크림'), ('base_product_id', 8), ('product_ids', 15), ('product_ids', 310)])
        remove_url = seen['context']['remove_urls'][removed]
        assert guest_client.get(remove_url).status_code == 200
        ctx = seen['context']
        assert [ctx['base_product']['product_id']] + [p['product_id'] for p in ctx['compare_products']] == expected
        assert ctx['compare_ready'] is True
        assert ctx['q'] == '크림'

    # 두 개에서 하나, 마지막 한 개에서 빈 선택까지 차례로 제거해요.
    first = seen['context']['base_product']['product_id']
    guest_client.get(seen['context']['remove_urls'][first])
    ctx = seen['context']
    assert ctx['base_product']['product_id'] == 15
    assert ctx['compare_products'] == []
    assert ctx['compare_ready'] is False
    guest_client.get(ctx['remove_urls'][15])
    assert seen['context']['base_product'] is None
    assert seen['context']['compare_products'] == []


def test_facts_batch_matches_single_and_limits_round_trips(products, db_session):
    """묶음 조회는 단건의 값·순서를 유지하면서 제품 수만큼 DB 왕복이 늘지 않아요."""
    from sqlalchemy import event
    from backend.features.products.service import get_product_facts, get_product_facts_many
    from backend.common.errors import AppError

    with db_session() as db:
        ids = [8, 15, 310, 500, 8]
        statements = []

        def record(_conn, _cursor, sql, _params, _context, _many):
            statements.append(sql)

        engine = db.get_bind()
        event.listen(engine, 'before_cursor_execute', record)
        try:
            expected = [get_product_facts(db, pid) for pid in ids]
            single_count = len(statements)
            statements.clear()
            assert get_product_facts_many(db, ids) == expected
            print(f"제품 5개(중복 포함): 단건 {single_count}회 → 묶음 {len(statements)}회")
            assert len(statements) <= 9
            statements.clear()
            assert get_product_facts_many(db, []) == []
            assert statements == []
        finally:
            event.remove(engine, 'before_cursor_execute', record)
        # 다른 요청에서 변경된 값이 보이며 전역 캐시로 오래된 결과를 돌려주지 않아요.
        db.execute(text("UPDATE product SET product_name='갱신한 토너' WHERE product_id=8"))
        assert get_product_facts_many(db, [8])[0]['product']['product_name'] == '갱신한 토너'
        with pytest.raises(AppError) as exc:
            get_product_facts_many(db, [8, 999999])
        assert exc.value.code == 'PRODUCT_NOT_FOUND'

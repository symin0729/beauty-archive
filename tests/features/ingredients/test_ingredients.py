"""S9 성분 조회 (H-8): 4-23·4-24 JSON API, /ingredients 화면 주소, 홈 featured_ingredients (API 명세서 3-5·4-23·4-24·5장)."""

import pytest
from sqlalchemy import text


@pytest.fixture
def ingredients(db_session):
    """성분 5개와 제품 3개. 나이아신아마이드는 기능성 고시, 시트로넬올은 알레르기(다른 표기 시트로넬롤), 스쿠알란은 오일."""
    with db_session() as db:
        db.execute(text(
            "INSERT INTO evidence_source (source_id, source_name, source_type) VALUES "
            "(3, '알레르기 고시', 'mfds_notice'), (4, '올리브영', 'retailer_page'), (7, 'KCIA', 'manual')"
        ))
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, ingredients_raw, "
            "functional_check_status, verification_status, source_id, product_version) VALUES "
            "(1, 'G1', '맑은 토너', '브랜드A', 'toner', '정제수, 나이아신아마이드', 'unconfirmed', 'verified', 4, '1'), "
            "(2, 'G2', '촉촉 크림', '브랜드B', 'lotion/cream', '정제수, 나이아신아마이드, 스쿠알란, 시트로넬롤', 'unconfirmed', 'verified', 4, '1'), "
            "(3, 'G3', '순한 클렌저', '브랜드A', 'cleanser', '정제수', 'unconfirmed', 'verified', 4, '1')"
        ))
        db.execute(text(
            "INSERT INTO ingredient (ingredient_id, standard_name, english_name, aliases) VALUES "
            "(1, '정제수', 'Water', NULL), (7, '나이아신아마이드', 'Niacinamide', NULL), "
            "(20, '스쿠알란', 'Squalane', NULL), (97, '시트로넬올', 'Citronellol', '시트로넬롤'), "
            "(11, '아데노신', 'Adenosine', NULL)"
        ))
        db.execute(text(
            "INSERT INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) VALUES "
            "(1, 1, '정제수', 1, 'mapped'), (1, 2, '나이아신아마이드', 7, 'mapped'), "
            "(2, 1, '정제수', 1, 'mapped'), (2, 2, '나이아신아마이드', 7, 'mapped'), "
            "(2, 3, '스쿠알란', 20, 'mapped'), (2, 4, '시트로넬롤', 97, 'mapped'), "
            "(3, 1, '정제수', 1, 'mapped')"
        ))
        db.execute(text(
            "INSERT INTO allergen (allergen_id, allergen_name, match_names, source_id) VALUES "
            "(19, '시트로넬올', '시트로넬올|시트로넬롤', 3), (1, '아밀신남알', '아밀신남알', 3)"
        ))
        db.execute(text(
            "INSERT INTO ingredient_oil_type (ingredient_id, oil_type, kcia_definition, source_id) VALUES "
            "(20, 'oil', '스쿠알렌에 수소를 첨가한 탄화수소이다.', 7)"
        ))
        # 기능성 고시 성분은 식약처 기능성 데이터의 주성분 칸에서 정해진다 (12-14)
        db.execute(text(
            "INSERT INTO functional_cosmetics_claim (product_id, functional_category_id, api_efficacy_text, active_ingredient, is_estimated, "
            "mapping_status, verification_status, taxonomy_version) VALUES (1, 'FT02', '주름 개선', '나이아신아마이드|아데노신', 0, 'mapped', 'verified', '1.0')"
        ))
        db.commit()


# ── 4-23 성분 검색 ─────────────────────────────────────────


def test_search_by_korean_english_alias(client, ingredients):
    assert [i["ingredient_id"] for i in client.get("/api/ingredients", params={"q": "나이아신"}).json()["items"]] == [7]
    assert [i["ingredient_id"] for i in client.get("/api/ingredients", params={"q": "squal"}).json()["items"]] == [20]
    assert [i["ingredient_id"] for i in client.get("/api/ingredients", params={"q": "시트로넬롤"}).json()["items"]] == [97]


def test_search_card_shape_and_marks(client, ingredients):
    body = client.get("/api/ingredients").json()
    assert body["total"] == 5 and body["page"] == 1 and body["size"] == 20
    # 많은 제품에 든 성분부터: 정제수 3 → 나이아신아마이드 2 → 스쿠알란·시트로넬올 1 → 아데노신 0
    assert [i["ingredient_id"] for i in body["items"]] == [1, 7, 20, 97, 11]
    cards = {i["ingredient_id"]: i for i in body["items"]}
    assert set(cards[7]) == {"ingredient_id", "standard_name", "english_name", "product_count",
                             "is_functional_ingredient", "allergen_name", "oil_type"}
    assert cards[7]["product_count"] == 2 and cards[7]["is_functional_ingredient"] is True
    assert cards[97]["allergen_name"] == "시트로넬올" and cards[97]["is_functional_ingredient"] is False
    assert cards[20]["oil_type"] == "oil" and cards[1]["oil_type"] is None and cards[1]["allergen_name"] is None


def test_search_no_result_is_not_error(client, ingredients):
    res = client.get("/api/ingredients", params={"q": "없는성분"})
    assert res.status_code == 200 and res.json()["items"] == [] and res.json()["total"] == 0


# ── 4-24 성분 상세 ─────────────────────────────────────────


def test_detail(client, ingredients):
    body = client.get("/api/ingredients/97").json()
    assert body["ingredient"]["standard_name"] == "시트로넬올" and body["ingredient"]["product_count"] == 1
    assert body["aliases"] == ["시트로넬롤"] and body["kcia_definition"] is None
    assert [p["product_id"] for p in body["products"]] == [2]


def test_detail_oil_definition_and_paging(client, ingredients):
    assert client.get("/api/ingredients/20").json()["kcia_definition"] == "스쿠알렌에 수소를 첨가한 탄화수소이다."
    body = client.get("/api/ingredients/1", params={"size": 2}).json()
    assert body["ingredient"]["product_count"] == 3 and [p["product_id"] for p in body["products"]] == [1, 3]
    body = client.get("/api/ingredients/1", params={"size": 2, "page": 2}).json()
    assert [p["product_id"] for p in body["products"]] == [2]


def test_detail_not_found(client, ingredients):
    res = client.get("/api/ingredients/9999")
    assert res.status_code == 404 and res.json()["error"]["code"] == "INGREDIENT_NOT_FOUND"


# ── 화면 주소 ──────────────────────────────────────────────


@pytest.fixture
def seen(monkeypatch):
    """화면 주소가 템플릿에 넘긴 값을 그대로 잡아 둔다 (API 명세서 5-2 확인용)."""
    from fastapi.responses import HTMLResponse

    from backend.features.ingredients import pages as ingredient_pages
    from backend.features.products import pages as product_pages

    box = {}

    def fake_render(request, template, context, status_code=200):
        box.update(template=template, context=context)
        return HTMLResponse("ok", status_code=status_code)

    monkeypatch.setattr(ingredient_pages, "render", fake_render)
    monkeypatch.setattr(product_pages, "render", fake_render)
    return box


def test_pages_need_user(client, ingredients):
    for url in ("/ingredients", "/ingredients/7"):
        res = client.get(url, follow_redirects=False)
        assert res.status_code == 303 and res.headers["location"] == "/"


def test_search_page_before_search_shows_groups(guest_client, ingredients, seen):
    assert guest_client.get("/ingredients").status_code == 200
    ctx = seen["context"]
    assert seen["template"] == "features/ingredients/search.html"
    assert ctx["items"] == [] and ctx["q"] == ""
    assert [i["ingredient_id"] for i in ctx["functional_ingredients"]] == [7, 11]  # 고시 성분 중 DB에 있는 것
    assert [i["ingredient_id"] for i in ctx["allergen_ingredients"]] == [97]


def test_search_page_with_query(guest_client, ingredients, seen):
    guest_client.get("/ingredients", params={"q": "정제수"})
    ctx = seen["context"]
    assert [i["ingredient_id"] for i in ctx["items"]] == [1] and ctx["functional_ingredients"] == []
    assert ctx["has_more"] is False and ctx["next_page_url"].startswith("/ingredients?q=")


def test_detail_page(guest_client, ingredients, seen):
    assert guest_client.get("/ingredients/7").status_code == 200
    ctx = seen["context"]
    assert seen["template"] == "features/ingredients/detail.html"
    assert ctx["ingredient"]["standard_name"] == "나이아신아마이드" and ctx["back_url"] == "/ingredients"
    assert [p["product_id"] for p in ctx["products"]] == [1, 2] and ctx["vanity_product_ids"] == []


def test_detail_page_not_found_shows_notice(guest_client, ingredients):
    res = guest_client.get("/ingredients/9999")
    assert res.status_code == 404 and "등록되지 않은 성분이에요." in res.text


def test_featured_ingredients(db_session, ingredients):
    from backend.features.ingredients.service import featured_ingredients

    # 목록 기능은 유지하되, 이 목록을 표시하지 않는 홈 방문에서는 호출하지 않아요.
    with db_session() as db:
        assert [i["ingredient_id"] for i in featured_ingredients(db)] == [7]


# ── 홈 검색창에서 성분도 찾기 (S9, H-8) ─────────────────────


def test_home_search_finds_ingredients(guest_client, ingredients, seen):
    guest_client.get("/search", params={"purpose": "explore", "q": "나이아신아마이드"})
    ctx = seen["context"]
    assert [i["ingredient_id"] for i in ctx["ingredient_items"]] == [7]
    assert ctx["ingredient_items"][0]["product_count"] == 2 and ctx["ingredient_total"] == 1
    assert ctx["ingredient_search_url"].startswith("/ingredients?q=")
    # 제품명·브랜드에는 없지만 나이아신아마이드가 전성분에 든 제품 1·2가 제품 결과에도 나옴
    assert [(i["product_id"], i["matched_ingredient"]) for i in ctx["items"]] == [(1, "나이아신아마이드"), (2, "나이아신아마이드")]
    assert ctx["total"] == 2


def test_home_search_ingredients_only_for_explore(guest_client, ingredients, seen):
    guest_client.get("/search", params={"purpose": "explore", "q": "없는성분"})
    assert seen["context"]["ingredient_items"] == [] and seen["context"]["ingredient_search_url"] is None
    guest_client.get("/search", params={"purpose": "vanity", "q": "나이아신아마이드"})  # 화장대 추가 검색에는 안 나옴
    assert seen["context"]["ingredient_items"] == [] and seen["context"]["ingredient_total"] == 0


# ── 흔히 부르는 이름으로 찾기 (COMMON_NAMES) ─────────────────


def test_common_name_search(db_session):
    from backend.features.ingredients import service
    with db_session() as db:
        db.execute(text(
            "INSERT INTO ingredient (ingredient_id, standard_name, english_name) VALUES "
            "(9001, '하이알루로닉애씨드', 'Hyaluronic Acid'), (9002, '아스코빅애씨드', 'Ascorbic Acid')"
        ))
        db.commit()
        assert [i["ingredient_id"] for i in service.search_ingredients(db, q="히알루론산")["items"]] == [9001]
        assert [i["ingredient_id"] for i in service.search_ingredients(db, q="비타민C")["items"]] == [9002]  # 대소문자 무시
        assert service.search_ingredients(db, q="하이알루로")["total"] == 1  # 사전 이름도 그대로 찾아짐
        assert service.search_ingredients(db, q="히알루론산 아스코빅")["total"] == 0  # 낱말은 모두 맞아야 함


def test_common_names_all_found_in_real_names():
    """짝 목록의 오른쪽 말이 비어 있지 않고, 왼쪽 이름은 소문자로 적혀 있다 (word.lower()로 찾으므로)."""
    from backend.features.ingredients.service import COMMON_NAMES
    for name, targets in COMMON_NAMES.items():
        assert name == name.lower() and targets and all(t.strip() for t in targets)


# ── 자동 바꿈 규칙 (SPELLING_RULES·ACID_ENDINGS) ─────────────


@pytest.mark.parametrize("word, expected", [
    ("살리실산", "살리실릭애씨드"),
    ("아스코르브산", "아스코빅애씨드"),
    ("히알루론산", "하이알루로닉애씨드"),
    ("스테아르산", "스테아릭애씨드"),
    ("락트산", "락틱애씨드"),
    ("소르빈산", "소르빅애씨드"),
    ("트라넥삼산", "트라넥사믹애씨드"),
    ("부틸렌글리콜", "부틸렌글라이콜"),
    ("트리글리세라이드", "트라이글리세라이드"),
    ("디메치콘", "다이메치콘"),
    ("디메치콘", "다이메티콘"),
    ("가수분해콜라겐", "하이드롤라이즈드콜라겐"),
    ("글루코스", "글루코오스"),
    ("셀룰로스", "셀룰로오스"),
    ("이소프로필팔미테이트", "아이소프로필팔미테이트"),
    ("올리브유", "올리브오일"),
    ("해바라기유", "해바라기씨오일"),
])
def test_variants_rules(word, expected):
    from backend.features.ingredients.service import _variants
    found = _variants(word)
    assert found[0] == word and expected in found


def test_variants_short_or_plain_word():
    from backend.features.ingredients.service import _variants
    assert _variants("산") == ["산"]  # 한 글자 "산"은 바꾸지 않음
    assert _variants("판테놀") == ["판테놀"]


# ── 홈 검색 제품 결과에 성분이 든 제품도 (S9) ────────────────


def test_home_search_name_match_first(guest_client, ingredients, seen):
    """제품명으로 맞은 제품이 먼저(matched_ingredient None), 그다음 성분으로 맞은 제품."""
    guest_client.get("/search", params={"purpose": "explore", "q": "크림"})  # 제품 2 "촉촉 크림"만, 성분 없음
    assert [(i["product_id"], i["matched_ingredient"]) for i in seen["context"]["items"]] == [(2, None)]
    guest_client.get("/search", params={"purpose": "explore", "q": "스쿠알란"})
    assert [(i["product_id"], i["matched_ingredient"]) for i in seen["context"]["items"]] == [(2, "스쿠알란")]


def test_home_search_ingredient_products_only_explore(guest_client, ingredients, seen):
    """화장대 추가(vanity) 검색은 지금처럼 제품명·브랜드만, matched_ingredient 없음."""
    guest_client.get("/search", params={"purpose": "vanity", "q": "나이아신아마이드"})
    assert seen["context"]["items"] == [] and seen["context"]["total"] == 0


def test_home_search_common_name_finds_products(guest_client, ingredients, seen, db_session):
    """흔한 이름(비타민B3 → 나이아신)으로도 그 성분이 든 제품이 나옴."""
    guest_client.get("/search", params={"purpose": "explore", "q": "비타민B3"})
    assert {i["product_id"] for i in seen["context"]["items"]} == {1, 2}


# ── 짝 목록 파일·띄어쓰기·붙임표 ─────────────────────────────


def test_common_names_file_loaded():
    """common_names.csv(성분마다 한 줄)에서 읽는다. 흔한 이름 → 그 이름이 적힌 줄의 표준 이름들."""
    import csv

    from backend.features.ingredients.service import COMMON_NAMES, COMMON_NAMES_FILE
    rows = list(csv.DictReader(COMMON_NAMES_FILE.open(encoding="utf-8")))
    assert len(rows) == len({r["성분_번호"] for r in rows})  # 성분마다 한 줄
    assert COMMON_NAMES["구연산"] == ["시트릭애씨드"]
    assert "락토바실러스" in COMMON_NAMES["유산균"]
    assert len(COMMON_NAMES) > 100


def test_spaced_common_name_joined():
    """'비타민 C'처럼 띄어 써도 붙이면 짝 목록 이름이면 한 낱말로 본다."""
    from backend.features.ingredients.service import _word_groups
    assert _word_groups("비타민 C")[0][0] == "비타민C" and "아스코빅애씨드" in _word_groups("비타민 C")[0]
    assert len(_word_groups("병풀 토너")) == 2  # 짝 목록 이름이 아니면 그대로 두 낱말


def test_search_ignores_spaces_and_hyphens(db_session):
    from backend.features.ingredients import service
    with db_session() as db:
        db.execute(text(
            "INSERT INTO ingredient (ingredient_id, standard_name, english_name) VALUES "
            "(9101, '베타-글루칸', 'Beta-Glucan'), (9102, '클로렐라 불가리스추출물', 'Chlorella Vulgaris Extract')"
        ))
        db.commit()
        assert [i["ingredient_id"] for i in service.search_ingredients(db, q="베타글루칸")["items"]] == [9101]
        assert [i["ingredient_id"] for i in service.search_ingredients(db, q="클로렐라불가리스")["items"]] == [9102]

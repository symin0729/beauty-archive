"""성분 아카이브 S-09, S-10 추가 기능 및 정책 검증 테스트."""

import pytest
from sqlalchemy import text


@pytest.fixture
def archive_data(db_session):
    with db_session() as db:
        # 1. 근거 출처
        db.execute(text(
            "INSERT INTO evidence_source (source_id, source_name, source_type, source_url, publication_date, accessed_at) VALUES "
            "(3, '알레르기 고시', 'mfds_notice', 'https://mfds.go.kr', '2026-01-01', '2026-12-11'), "
            "(4, '올리브영', 'retailer_page', 'https://oliveyoung.co.kr', NULL, '2026-12-11'), "
            "(7, 'KCIA', 'manual', NULL, NULL, NULL), "
            "(8, '성분 효능 문헌', 'literature', 'https://pubmed.ncbi.nlm.nih.gov/12345', '2024-05-10', '2026-12-13')"
        ))
        
        # 2. 제품
        db.execute(text(
            "INSERT INTO product (product_id, goods_no, product_name, brand, category, ingredients_raw, "
            "functional_check_status, verification_status, source_id, product_version) VALUES "
            "(1, 'G1', '데일리 밸런싱 토너', '샘플 브랜드 A', 'toner', '정제수, 나이아신아마이드', 'unconfirmed', 'verified', 4, '1'), "
            "(2, 'G2', '컨디션 케어 앰플', '샘플 브랜드 B', 'ampoule', '정제수, 나이아신아마이드, 스쿠알란', 'unconfirmed', 'verified', 4, '1'), "
            "(3, 'G3', '수분 보호 크림', '샘플 브랜드 C', 'lotion/cream', '정제수, 시트로넬올', 'unconfirmed', 'verified', 4, '1')"
        ))

        # 3. 성분 (CAS 번호 및 이명 포함)
        db.execute(text(
            "INSERT INTO ingredient (ingredient_id, standard_name, english_name, aliases, cas_no) VALUES "
            "(1, '정제수', 'Water', NULL, '7732-18-5'), "
            "(7, '나이아신아마이드', 'Niacinamide', '니코틴아마이드|비타민B3', '98-92-0'), "
            "(20, '스쿠알란', 'Squalane', '스쿠알렌수소화물', NULL), "
            "(97, '시트로넬올', 'Citronellol', '시트로넬롤', NULL)"
        ))

        # 4. 제품-성분 매핑
        db.execute(text(
            "INSERT INTO product_ingredient (product_id, ingredient_order, raw_ingredient_name, ingredient_id, mapping_status) VALUES "
            "(1, 1, '정제수', 1, 'mapped'), (1, 2, '나이아신아마이드', 7, 'mapped'), "
            "(2, 1, '정제수', 1, 'mapped'), (2, 2, '나이아신아마이드', 7, 'mapped'), (2, 3, '스쿠알란', 20, 'mapped'), "
            "(3, 1, '정제수', 1, 'mapped'), (3, 2, '시트로넬올', 97, 'mapped')"
        ))

        # 5. 알레르기 및 오일류
        db.execute(text(
            "INSERT INTO allergen (allergen_id, allergen_name, match_names, source_id) VALUES "
            "(19, '시트로넬올', '시트로넬올|시트로넬롤', 3)"
        ))
        db.execute(text(
            "INSERT INTO ingredient_oil_type (ingredient_id, oil_type, kcia_definition, source_id) VALUES "
            "(20, 'oil', '스쿠알렌에 수소를 첨가한 탄화수소이다.', 7)"
        ))

        # 6. 트랙 A: 기능성화장품 인정 (미백: 확정/verified, 주름: 추정/verified, 자외선: rejected, 미검토: in_review)
        db.execute(text(
            "INSERT INTO functional_cosmetics_claim (product_id, functional_category_id, api_efficacy_text, active_ingredient, is_estimated, "
            "mapping_status, verification_status, taxonomy_version) VALUES "
            "(1, 'FT01', '피부의 미백에 도움을 준다.', '나이아신아마이드', 0, 'mapped', 'verified', '1.0'), "
            "(2, 'FT02', '피부의 주름개선에 도움을 준다.', '나이아신아마이드', 1, 'mapped', 'verified', '1.0'), "
            "(3, 'FT03', '자외선으로부터 피부를 보호한다.', '나이아신아마이드', 0, 'mapped', 'rejected', '1.0'), "
            "(3, 'FT01', '피부의 미백에 도움을 준다.', '나이아신아마이드', 0, 'mapped', 'in_review', '1.0')"
        ))

        # 7. 기능 마스터 (GT01: 보습, GT02: 피부장벽)
        db.execute(text(
            "INSERT OR REPLACE INTO function (function_id, function_name, definition, taxonomy_version) VALUES "
            "('GT01', '보습', '피부 수분 유지', '1.0'), "
            "('GT02', '피부장벽', '피부 장벽 강화', '1.0')"
        ))

        # 8. 트랙 B: 성분-기능 연결 (verified 1개, rejected 1개)
        db.execute(text(
            "INSERT INTO ingredient_function (ingredient_id, function_id, evidence_summary, source_id, verification_status, reviewed_at) VALUES "
            "(7, 'GT01', '나이아신아마이드의 보습 및 수분 손실 개선 연구 요약.', 8, 'verified', '2026-12-13'), "
            "(7, 'GT02', '근거 약함으로 기각된 연구.', 8, 'rejected', '2026-12-13')"
        ))
        db.commit()


def test_api_category_filtering(client, archive_data):
    """API 카테고리 필터 동작 확인: functional, allergen, oil, all."""
    # functional
    res = client.get("/api/ingredients", params={"category": "functional"}).json()
    assert [i["ingredient_id"] for i in res["items"]] == [7]

    # allergen
    res = client.get("/api/ingredients", params={"category": "allergen"}).json()
    assert [i["ingredient_id"] for i in res["items"]] == [97]

    # oil
    res = client.get("/api/ingredients", params={"category": "oil"}).json()
    assert [i["ingredient_id"] for i in res["items"]] == [20]

    # all
    res = client.get("/api/ingredients", params={"category": "all"}).json()
    assert len(res["items"]) == 4


def test_api_ingredient_detail_tracks_and_cas(client, archive_data):
    """성분 상세 API에 cas_no, track_a, track_b, aliases가 규격대로 포함되는지 검증."""
    res = client.get("/api/ingredients/7").json()
    assert res["ingredient"]["standard_name"] == "나이아신아마이드"
    assert res["cas_no"] == "98-92-0"
    assert "니코틴아마이드" in res["aliases"]

    # 트랙 A: verified 상태인 확정 1건, 추정 1건만 조회 (rejected, in_review는 제외)
    track_a = res["track_a"]
    assert len(track_a) == 2
    claims = {t["function_name"]: t["is_estimated"] for t in track_a}
    assert claims["미백"] == 0
    assert claims["주름 개선"] == 1
    assert "자외선 차단" not in claims

    # 트랙 B: verified 1건만 노출, rejected는 절대 노출되지 않음
    track_b = res["track_b"]
    assert len(track_b) == 1
    assert track_b[0]["function_name"] == "보습"
    assert track_b[0]["verification_status"] == "verified"
    assert "수분 손실" in track_b[0]["evidence_summary"]
    assert track_b[0]["source"]["source_name"] == "성분 효능 문헌"
    assert track_b[0]["source"]["source_url"] == "https://pubmed.ncbi.nlm.nih.gov/12345"


def test_ingredients_html_page_rendering(guest_client, archive_data):
    """HTML 목록 페이지가 정상 렌더링되며 필터 칩 및 카드 요소를 포함하는지 검증."""
    res = guest_client.get("/ingredients")
    assert res.status_code == 200
    html = res.text
    assert "성분 아카이브" in html
    assert "전체" in html
    assert "기능성 고시" in html
    assert "알레르기 고시" in html
    assert "오일류" in html
    assert "나이아신아마이드" in html


def test_ingredient_detail_html_page_rendering(guest_client, archive_data):
    """HTML 상세 페이지 렌더링 검증: CAS 번호, 트랙 A, 트랙 B(verified), 제품 목록."""
    res = guest_client.get("/ingredients/7")
    assert res.status_code == 200
    html = res.text
    assert "나이아신아마이드" in html
    assert "Niacinamide" in html
    assert "98-92-0" in html
    assert "트랙 A · 기능성화장품" in html
    assert "미백" in html
    assert "(추정)" in html
    assert "트랙 B · 원료적 효능" in html
    assert "보습 관련 연구" in html
    assert "verified" in html
    # rejected 항목은 노출되지 않아야 함
    assert "근거 약함으로 기각된 연구" not in html
    # 포함된 제품
    assert "데일리 밸런싱 토너" in html
    assert "컨디션 케어 앰플" in html
    assert "제품 상세 보기" in html
    assert "search-grid-card" in html
    assert "grid-card-img-wrap" in html
    assert "grid-card-price" in html

    # 추정 정보 안내 문구 표시 검증
    notice = "추정 표기는 제품 보고 내용을 바탕으로 연결한 결과이며, 식약처가 해당 성분의 기능성을 별도로 인정했다는 의미는 아닙니다."
    assert notice in html


def test_ingredient_detail_definition_separated_from_formulation(guest_client, archive_data):
    """성분 정의(kcia_definition)는 기본 정보의 '기원 및 정의'에 표시되고, 배합목적은 빈 상태 안내 유지."""
    res = guest_client.get("/ingredients/20")  # 스쿠알란 (오일류, kcia_definition 있음, 배합목적 없음)
    assert res.status_code == 200
    html = res.text

    # 기본 정보 영역에 '기원 및 정의' 라벨과 정의 텍스트 노출
    assert "기원 및 정의" in html
    assert "스쿠알렌에 수소를 첨가한 탄화수소이다." in html

    # 배합목적 영역에는 빈 상태 문구 노출
    assert "현재 등록된 배합목적 정보가 없습니다." in html

    # 추정 정보가 없으므로 추정 안내 문구 미노출
    notice = "추정 표기는 제품 보고 내용을 바탕으로 연결한 결과이며, 식약처가 해당 성분의 기능성을 별도로 인정했다는 의미는 아닙니다."
    assert notice not in html

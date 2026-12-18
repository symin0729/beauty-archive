"""루틴 분석 결과 화면이 쓰는 추가 정보 (태그별 묶음·전성분·보고번호·확인 상태). 판정은 바꾸지 않는다."""

from sqlalchemy import text

from backend.features.analysis.repository import select_ingredient_tags
from backend.features.analysis.schemas import OverlapReport
from backend.features.analysis.service import overlap_report

TAG_NAMES = {"FT01": "미백", "FT02": "주름 개선"}


def _fact(pid, tags=(), ings=((11, "아데노신", True),), status="registered"):
    return {
        "product": {"product_id": pid, "product_name": f"QA 제품 {pid}", "brand": "QA", "category": "toner",
                    "volume": None, "image_url": None, "verification_status": "verified"},
        "product_version": "v1", "ingredients_raw": "원문", "functional_check_status": status,
        "ingredients": [{"ingredient_id": i, "standard_name": n, "raw_ingredient_name": n, "is_functional_ingredient": f,
                         "mapping_status": "mapped" if i else "unconfirmed"} for i, n, f in ings],
        "functional_tags": [{"function_id": fid, "function_name": TAG_NAMES[fid], "source_id": None,
                             "mfds_report_nos": nos} for fid, nos in tags],
    }


def test_tag_on_one_product_is_listed_but_not_an_overlap():
    report = overlap_report([_fact(1, [("FT02", [])]), _fact(2, [("FT01", []), ("FT02", [])])])
    overlap = report["functional_overlap"]
    assert [t["function_id"] for t in overlap["items"]] == ["FT02"]
    assert overlap["single_items"] == [{"function_id": "FT01", "function_name": "미백", "product_ids": [2]}]
    assert [g["function_id"] for g in overlap["groups"]] == ["FT02", "FT01"]


def test_single_tag_alone_does_not_change_the_result():
    report = overlap_report([_fact(1, [("FT01", [])], ings=[(1, "정제수", False)]), _fact(2, ings=[(1, "정제수", False)])])
    assert report["result_status"] == "no_overlap"
    assert report["functional_overlap"]["items"] == []


def test_shared_ingredient_goes_under_its_tag_or_stays_ungrouped():
    facts = [_fact(1), _fact(2)]
    linked = overlap_report(facts, None, {11: [("FT02", "주름 개선")]})["functional_overlap"]
    assert linked["groups"][0]["product_ids"] == []  # 성분은 겹치지만 그 기능성으로 등록된 제품은 없음
    assert linked["groups"][0]["ingredients"][0]["standard_name"] == "아데노신"
    assert linked["ungrouped_ingredients"] == []
    assert len(overlap_report(facts)["functional_overlap"]["ungrouped_ingredients"]) == 1


def test_product_record_keeps_ingredients_numbers_and_check_status():
    facts = [_fact(1, [("FT02", ["2024053896"])], ings=[(1, "정제수", False), (None, "모름", False)]),
             _fact(2, status="unconfirmed")]
    facts[0]["allergens"] = [{"allergen_id": 1, "allergen_name": "리모넨"}]
    facts[0]["fragrance_status"] = "listed"
    facts[0]["fragrance_names"] = ["향료"]
    facts[0]["oil_ingredients"] = {"oil": ["호호바씨오일"], "essential_oil": [], "silicone": [], "solubilizer": []}

    first, second = overlap_report(facts)["products"]
    assert [(i["ingredient_id"], i["raw_ingredient_name"]) for i in first["ingredients"]] == [(1, "정제수"), (None, "모름")]
    assert first["report_nos"] == {"FT02": ["2024053896"]} and second["report_nos"] == {}
    assert (first["functional_check_status"], second["functional_check_status"]) == ("registered", "unconfirmed")
    # 12-18 J-10: 알레르기 유발 성분·향료·오일류 표기 보존
    assert first["allergens"] == [{"allergen_id": 1, "allergen_name": "리모넨"}]
    assert first["fragrance_status"] == "listed"
    assert first["fragrance_names"] == ["향료"]
    assert first["oil_ingredients"]["oil"] == ["호호바씨오일"]
    assert second["allergens"] == []
    assert second["fragrance_status"] is None


def test_api_response_shape_is_unchanged():
    data = OverlapReport.model_validate(overlap_report([_fact(1), _fact(2)])).model_dump()
    assert set(data["products"][0]) == {"product", "product_version", "included"}
    assert set(data["functional_overlap"]) == {"status", "items", "ingredients"}


def test_ingredient_tags_come_from_mfds_data(db_session):
    """주성분 이름이 표준 이름·다른 표기와 (띄어쓰기 빼고) 같으면 그 태그의 성분. 취소된 줄은 안 씀."""
    with db_session() as db:
        db.execute(text("INSERT INTO product (product_id, goods_no, product_name, brand, category, functional_check_status) "
                        "VALUES (9001, 'QA9001', 'QA 제품', 'QA', 'toner', 'registered')"))
        db.execute(text("INSERT INTO ingredient (ingredient_id, standard_name, aliases) "
                        "VALUES (9001, 'QA성분', 'QA 다른이름'), (9002, 'QA취소', NULL)"))
        for fid, name, status in (("FT01", "QA다른이름", "verified"), ("FT02", "QA취소", "rejected")):
            db.execute(text("INSERT INTO functional_cosmetics_claim (product_id, functional_category_id, api_efficacy_text, "
                            "active_ingredient, is_estimated, mapping_status, verification_status, taxonomy_version) "
                            "VALUES (9001, :f, 'QA', :n, 0, 'mapped', :s, '1.0')"), {"f": fid, "n": name, "s": status})
        tags = select_ingredient_tags(db)
    assert [fid for fid, _ in tags[9001]] == ["FT01"]
    assert 9002 not in tags

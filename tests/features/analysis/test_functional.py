"""루틴 분석 #1 기능성 중복 계산 (backend/features/analysis/functional.py)."""

from backend.features.analysis.functional import functional_overlap as _overlap


def functional_overlap(facts, verified=None):
    """verified를 안 주면 모든 태그를 검토 끝난 것으로 본다 (계산 규칙만 시험)."""
    if verified is None:
        verified = {(f["product"]["product_id"], t["function_id"]) for f in facts for t in f["functional_tags"]}
    return _overlap(facts, verified)


def _ing(iid, name, raw=None, functional=True):
    return {"ingredient_id": iid, "standard_name": name, "raw_ingredient_name": raw or name,
            "mapping_status": "mapped" if iid else "unconfirmed", "is_functional_ingredient": functional}


def _tag(fid, name, source=1):
    return {"function_id": fid, "function_name": name, "ingredient_names": [], "is_estimated": False, "source_id": source}


def _fact(pid, tags=(), ings=(), raw="정제수", status="verified"):
    return {"product": {"product_id": pid, "verification_status": status}, "ingredients_raw": raw,
            "functional_tags": list(tags), "ingredients": list(ings)}


WATER = _ing(1, "정제수", functional=False)
NIA = _ing(7, "나이아신아마이드")
ADE = _ing(11, "아데노신")
ARB = _ing(329, "알부틴")


def test_planning_example_toner_ampoule_cream():
    """planning/05 예시: 미백 3개, 나이아신아마이드·알부틴 2개씩, 주름 개선(1개)은 빠짐."""
    toner = _fact(930, [_tag("FT01", "미백", 10), _tag("FT02", "주름 개선", 11)], [WATER, NIA, ADE])
    ampoule = _fact(1326, [_tag("FT01", "미백", 12)], [WATER, NIA, ARB])
    cream = _fact(231, [_tag("FT01", "미백", 13)], [WATER, ARB])
    result = functional_overlap([toner, ampoule, cream])
    assert result["found"] is True
    assert result["tags"] == [{"function_id": "FT01", "function_name": "미백",
                               "product_ids": [231, 930, 1326], "source_ids": [10, 12, 13]}]
    assert [i["standard_name"] for i in result["ingredients"]] == ["나이아신아마이드", "알부틴"]
    assert result["ingredients"][0]["product_ids"] == [930, 1326]


def test_common_non_functional_ingredient_is_not_overlap():
    """정제수만 같으면 기능성 중복이 아니다 (지금 서버와 다른 점)."""
    result = functional_overlap([_fact(1, ings=[WATER]), _fact(2, ings=[WATER])])
    assert result == {"found": False, "tags": [], "ingredients": []}


def test_counted_once_per_product():
    """한 제품에 미백 태그가 두 줄 있어도 1개 제품으로 센다."""
    a = _fact(1, [_tag("FT01", "미백", 1), _tag("FT01", "미백", 2)], [NIA, NIA])
    b = _fact(2, ings=[ADE])
    result = functional_overlap([a, b])
    assert result["found"] is False


def test_excluded_products_are_not_counted():
    """전성분 없는 제품·검수 안 끝난 제품은 overlap_report처럼 뺀다."""
    a = _fact(1, [_tag("FT01", "미백")], [NIA])
    no_raw = _fact(2, [_tag("FT01", "미백")], [NIA], raw=None)
    unverified = _fact(3, [_tag("FT01", "미백")], [NIA], status="manual_review")
    assert functional_overlap([a, no_raw, unverified])["found"] is False


def test_raw_name_keeps_percent_and_order_by_product_count():
    a = _fact(1, ings=[_ing(7, "나이아신아마이드", "나이아신아마이드(5%)"), ARB])
    b = _fact(2, ings=[NIA, ARB])
    c = _fact(3, ings=[ARB])
    result = functional_overlap([a, b, c])
    assert [i["standard_name"] for i in result["ingredients"]] == ["알부틴", "나이아신아마이드"]
    assert result["ingredients"][1]["raw_names"] == [{"product_id": 1, "raw_ingredient_name": "나이아신아마이드(5%)"},
                                                     {"product_id": 2, "raw_ingredient_name": "나이아신아마이드"}]


def test_only_verified_tags_are_counted():
    """J-4 B: 검토 안 끝난 태그는 세지 않는다. 고시 성분은 그대로 센다."""
    a = _fact(1, [_tag("FT01", "미백")], [NIA])
    b = _fact(2, [_tag("FT01", "미백")], [NIA])
    result = functional_overlap([a, b], verified={(1, "FT01")})
    assert result["tags"] == []
    assert [i["standard_name"] for i in result["ingredients"]] == ["나이아신아마이드"]
    assert functional_overlap([a, b], verified={(1, "FT01"), (2, "FT01")})["tags"][0]["product_ids"] == [1, 2]

"""비교 요약 3줄(summary)이 제품 사실의 기능성 태그를 제대로 읽는지 (12-19 버그 고침)."""

from backend.features.analysis.service import build_comparison_summary


def _col(name, tags, raw="정제수", status="verified"):
    return {"product": {"product_name": name, "verification_status": status},
            "ingredients_raw": raw, "functional_tags": [{"function_name": t} for t in tags]}


def test_summary_reads_functional_tags_from_facts():
    s = build_comparison_summary([_col("달바", ["미백", "주름 개선"]), _col("넘버즈인", ["미백"])])
    assert s["same"] == ["미백 기능성은 비교한 모든 제품에 있어요."]
    assert s["different"] == ["달바에만 주름 개선 기능성이 있어요."]
    assert s["unverified"] == ["함량·제형·사용감까지 같다는 뜻은 아니에요."]


def test_summary_flags_missing_ingredients():
    s = build_comparison_summary([_col("A", []), _col("B", [], raw="")])
    assert s["same"] == ["모든 제품에 공통으로 들어 있는 기능성은 없어요."]
    assert "B의 전성분" in s["unverified"][0]

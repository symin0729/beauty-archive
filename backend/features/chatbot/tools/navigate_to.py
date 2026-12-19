"""도구 ④ navigate_to — 화면 이동 버튼 (명세서 §2.6·§4.3.4, §1.5 v1.8 결정).

- 버튼 문구·주소는 아래 NAV_ROUTES 표에서만 꺼낸다. LLM·사용자 입력으로 주소를 만들지 않는다.
- 주소에 넣는 값은 정수 번호(product_id·comparison_id·ingredient_id)뿐이다. 내부 상대 경로만.
- 번호가 필요한 버튼에 번호가 없으면 버튼을 만들지 않는다 (ok:false, MISSING_PARAM).
- 이동 버튼은 답변마다 최대 1개. 되묻기 고르기 버튼(pick_*)은 이 도구가 아니다.
"""

SPEC = {
    "name": "navigate_to",
    "description": "답변에 붙일 화면 이동 버튼의 문구와 주소를 화이트리스트에서 조회한다. 사용자가 화면 위치를 묻거나 결과 화면으로 안내할 때만 쓴다.",
    "parameters": {
        "type": "object",
        "properties": {
            "key": {"type": "string", "enum": ["my_vanity", "compare", "routine_analysis", "product_detail",
                                                "ingredient_dictionary", "search"]},
            "params": {"type": "object", "description": "선택. 예: {\"comparison_id\": 7} 또는 {\"product_id\": 1095} 또는 {\"ingredient_id\": 12}"},
        },
        "required": ["key"],
    },
}

# key: (버튼 문구, 주소 틀, 필요한 번호)
NAV_ROUTES: dict[str, tuple[str, str, str | None]] = {
    "my_vanity": ("내 화장대에서 보기", "/vanity", None),
    "compare": ("비교 화면으로 이동", "/compare/{comparison_id}", "comparison_id"),
    "routine_analysis": ("루틴 분석으로 이동", "/analysis", None),
    "product_detail": ("제품 상세로 이동", "/products/{product_id}", "product_id"),
    "ingredient_dictionary": ("성분사전에서 보기", "/ingredients/{ingredient_id}", "ingredient_id"),
    "search": ("제품 담으러 가기", "/search?purpose=vanity", None),
}


def run(key: str, params: dict | None = None) -> dict:
    if key not in NAV_ROUTES:
        return {"ok": False, "error_code": "UNKNOWN_NAV_KEY", "key": key}
    label, template, need = NAV_ROUTES[key]
    if need is None:
        return {"ok": True, "key": key, "label": label, "url": template}
    value = (params or {}).get(need)
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        return {"ok": False, "error_code": "MISSING_PARAM", "key": key, "param": need}
    return {"ok": True, "key": key, "label": label, "url": template.format(**{need: value})}


def action(key: str, params: dict | None = None) -> list[dict]:
    """답변 actions[]에 넣을 이동 버튼 (0개 또는 1개)."""
    r = run(key, params)
    return [{"type": "navigate", "key": r["key"], "label": r["label"], "url": r["url"]}] if r["ok"] else []

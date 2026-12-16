"""루틴 분석 #1 기능성 중복 계산 (카드 6 준비, 12-13).

같은 기능성 태그(FT01~FT05)나 같은 기능성 고시 성분(공통규칙 2.5, 기능성 데이터 주성분 기준)이 2개 이상 제품에 있는지 찾는다.
판정 말("위험", "빼세요")은 만들지 않고 겹친 사실만 돌려준다.

결정표 J1(12-13 팀 결정, planning/05): 이 결과가 루틴 분석 🟠 판정 기준이다 (service.overlap_report).
- 태그는 검토 끝난(`verified`) 줄만 센다 (J-4 답 B, planning/05 질문 3). J가 12-14 오전까지 식약처 대조로
  검토 상태를 채운다(M-13). 제품 상세·비교 표에 보이는 태그는 그대로 두고, 여기서만 거른다.
- 고시 성분은 전성분 기준이라 검토 상태와 상관없이 센다.
"""

from collections import defaultdict


def functional_overlap(facts: list[dict], verified_tags: set[tuple[int, str]] | None = None) -> dict:
    """제품 사실 정보(get_product_facts) 목록 → 겹치는 기능성 태그·성분.

    verified_tags: 셀 태그의 (제품 번호, 기능 번호) — repository.select_verified_claims. None이면 모든 태그를 센다

    - 전성분이 없거나 검수가 끝나지 않은 제품은 overlap_report와 똑같이 빼고 센다.
    - 한 제품 안에서 같은 태그·성분이 여러 번 나와도 한 번으로 센다.
    - 순서: 제품 수 많은 순 → 태그는 function_id 순, 성분은 이름 가나다순.
    """
    tag_products: dict[str, set[int]] = defaultdict(set)
    tag_names: dict[str, str] = {}
    tag_sources: dict[str, set[int]] = defaultdict(set)
    ing_products: dict[int, set[int]] = defaultdict(set)
    ing_names: dict[int, str] = {}
    ing_raw: dict[int, dict[int, str]] = defaultdict(dict)

    for fact in facts:
        product = fact["product"]
        if not fact["ingredients_raw"] or product["verification_status"] in ("unverifiable", "manual_review"):
            continue
        pid = product["product_id"]
        for tag in fact.get("functional_tags", []):
            fid = tag["function_id"]
            if verified_tags is not None and (pid, fid) not in verified_tags:
                continue
            tag_products[fid].add(pid)
            tag_names[fid] = tag["function_name"]
            if tag["source_id"] is not None:
                tag_sources[fid].add(tag["source_id"])
        for ing in fact["ingredients"]:
            iid = ing["ingredient_id"]
            if not ing.get("is_functional_ingredient") or iid is None or ing.get("mapping_status") != "mapped":
                continue
            ing_products[iid].add(pid)
            ing_names[iid] = ing["standard_name"]
            ing_raw[iid].setdefault(pid, ing["raw_ingredient_name"])  # 원문 이름(함량 % 포함) 그대로

    tags = [
        {"function_id": fid, "function_name": tag_names[fid], "product_ids": sorted(pids),
         "source_ids": sorted(tag_sources[fid])}
        for fid, pids in tag_products.items() if len(pids) >= 2
    ]
    tags.sort(key=lambda t: (-len(t["product_ids"]), t["function_id"]))

    ingredients = [
        {"ingredient_id": iid, "standard_name": ing_names[iid], "product_ids": sorted(pids),
         "raw_names": [{"product_id": p, "raw_ingredient_name": ing_raw[iid][p]} for p in sorted(pids)]}
        for iid, pids in ing_products.items() if len(pids) >= 2
    ]
    ingredients.sort(key=lambda i: (-len(i["product_ids"]), i["standard_name"]))

    return {"found": bool(tags or ingredients), "tags": tags, "ingredients": ingredients}


def single_product_tags(facts: list[dict], verified_tags: set[tuple[int, str]] | None = None) -> list[dict]:
    """제품 1개에만 있는 기능성 태그. 겹침 판정에는 쓰지 않고, 화면에서 겹친 태그와 나란히 보여 줄 때만 쓴다.

    제외 제품·검토 끝난 태그 기준은 functional_overlap과 같다.
    """
    found: dict[str, dict] = {}
    for fact in facts:
        product = fact["product"]
        if not fact["ingredients_raw"] or product["verification_status"] in ("unverifiable", "manual_review"):
            continue
        pid = product["product_id"]
        for tag in fact.get("functional_tags", []):
            fid = tag["function_id"]
            if verified_tags is not None and (pid, fid) not in verified_tags:
                continue
            entry = found.setdefault(fid, {"function_id": fid, "function_name": tag["function_name"], "product_ids": []})
            if pid not in entry["product_ids"]:
                entry["product_ids"].append(pid)
    return [found[fid] for fid in sorted(found) if len(found[fid]["product_ids"]) == 1]


def group_by_tag(tags: list[dict], single_tags: list[dict], ingredients: list[dict],
                 ingredient_tags: dict[int, list[tuple[str, str]]] | None = None) -> tuple[list[dict], list[dict]]:
    """화면용 묶음: 태그마다 등록 제품과 그 태그의 공통 기능성 성분. 판정은 바꾸지 않는다.

    순서: 겹친 태그 → 제품 1개에만 있는 태그 → 등록 제품은 없고 공통 성분만 있는 태그(product_ids가 빈 목록).
    태그와 짝이 없는 성분은 빠뜨리지 않고 두 번째 값으로 돌려준다.
    """
    groups = {t["function_id"]: {"function_id": t["function_id"], "function_name": t["function_name"],
                                 "product_ids": t["product_ids"], "ingredients": []} for t in [*tags, *single_tags]}
    ungrouped = []
    for ing in ingredients:
        linked = (ingredient_tags or {}).get(ing["ingredient_id"], [])
        for fid, name in linked:
            groups.setdefault(fid, {"function_id": fid, "function_name": name, "product_ids": [], "ingredients": []})
            groups[fid]["ingredients"].append(ing)
        if not linked:
            ungrouped.append(ing)
    return list(groups.values()), ungrouped

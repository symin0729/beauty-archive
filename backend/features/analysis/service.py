"""공통 성분은 표준 성분 ID로 계산. 결과는 저장한 그대로 다시 보여 준다."""

from collections import defaultdict
import json
from sqlalchemy.orm import Session
from backend.common.clock import now_iso
from backend.common.errors import AppError
from backend.config import (DATA_VERSION, RULE_VERSION, ROUTINE_TYPES, ROUTINE_LABELS, ROUTINE_STEPS,
                            FUNCTIONAL_TAGS_VERIFIED_ONLY)
from backend.features.products import service as products
from backend.features.vanity import service as vanity
from backend.features.analysis import repository
from backend.features.analysis.functional import functional_overlap, group_by_tag, single_product_tags


def build_comparison_summary(columns: list[dict]) -> dict:
    """2.6 제품 비교 결과 요약 3줄 생성 (규칙 기반 문장).
    
    1. 같은 것: 모든 비교 대상 제품에 공통으로 존재하는 기능성
    2. 다른 것: 특정 제품에만 단독으로 존재하는 기능성
    3. 확인 못 한 것: 전성분 미확인 또는 성분 검수 미완료 상태 안내
    """
    if not columns:
        return {"same": [], "different": [], "unverified": []}

    # 제품별 기능성 태그 목록 수집
    prod_tags: dict[str, set[str]] = {}
    unverified_names: list[str] = []

    for col in columns:
        p = col.get("product") or {}
        pname = p.get("clean_name") or p.get("product_name") or "제품"
        # 12-19 고침: 기능성 태그·전성분은 col 바로 아래에 있다 (col["product"]에는 없음)
        tags = {t["function_name"] if isinstance(t, dict) else t for t in col.get("functional_tags") or []}
        prod_tags[pname] = tags

        # 전성분 또는 검증 상태 확인
        raw = col.get("ingredients_raw") or ""
        vstatus = p.get("verification_status") or ""
        if not raw.strip() or vstatus != "verified":
            unverified_names.append(pname)

    all_tags_list = list(prod_tags.values())
    common_tags = set.intersection(*all_tags_list) if all_tags_list else set()

    same_lines = []
    if common_tags:
        tags_str = ", ".join(sorted(common_tags))
        same_lines.append(f"{tags_str} 기능성은 비교한 모든 제품에 있어요.")
    else:
        same_lines.append("모든 제품에 공통으로 들어 있는 기능성은 없어요.")

    diff_lines = []
    for pname, tags in prod_tags.items():
        unique_tags = tags - common_tags
        if unique_tags:
            tags_str = ", ".join(sorted(unique_tags))
            diff_lines.append(f"{pname}에만 {tags_str} 기능성이 있어요.")

    if not diff_lines:
        diff_lines.append("기능성 구성이 서로 거의 같거나 뚜렷한 차이가 없어요.")

    unverified_lines = []
    if unverified_names:
        names_str = ", ".join(unverified_names)
        unverified_lines.append(f"{names_str}의 전성분 또는 기능성 정보를 완전히 확인하지 못했어요.")
    unverified_lines.append("함량·제형·사용감까지 같다는 뜻은 아니에요.")

    return {
        "same": same_lines,
        "different": diff_lines,
        "unverified": unverified_lines,
    }


def compare(db: Session, user_id: int, base_product_id: int, product_ids: list[int]) -> dict:
    if not 1 <= len(product_ids) <= 2 or len(set(product_ids)) != len(product_ids) or base_product_id in product_ids:
        raise AppError("INVALID_REQUEST")
    all_pids = [base_product_id, *product_ids]
    columns = products.get_product_facts_many(db, all_pids)
    latest_logs = products.get_latest_usage_logs_for_products(db, user_id, all_pids)
    for col in columns:
        pid = col["product"]["product_id"]
        col["my_latest_usage_log"] = latest_logs.get(pid)
    result = {"created_at": now_iso(), "base_product_id": base_product_id, "columns": columns,
              "shared_ingredient_ids": shared_ingredient_ids(columns),
              "summary": build_comparison_summary(columns),
              "data_version": DATA_VERSION, "rule_version": RULE_VERSION}
    return repository.save(db, "comparison", user_id, result)


def shared_ingredient_ids(columns: list[dict]) -> list[int]:
    """4-11 v2.0: 비교한 제품 중 2개 이상에 들어 있는 표준 성분 번호, 작은 번호 순 (전성분 🟡 색칠).

    한 제품 안에서 같은 번호가 두 번 나와도 한 번으로 센다. 미연결 성분(번호 없음)은 넣지 않는다.
    """
    counts: dict[int, int] = defaultdict(int)
    for col in columns:
        for iid in {i["ingredient_id"] for i in col["ingredients"] if i["ingredient_id"] is not None}:
            counts[iid] += 1
    return sorted(iid for iid, n in counts.items() if n >= 2)


def overlap_report(facts: list[dict], verified_tags: set[tuple[int, str]] | None = None,
                   ingredient_tags: dict[int, list[tuple[str, str]]] | None = None) -> dict:
    """AC-04·AC-09·AC-14: 제품별 중복 제거, 미매핑·제외 범위를 보존.

    결정표 J1 (12-13 팀 결정, planning/05):
    - 🟠 overlap_found = 같은 기능성 태그 또는 같은 고시 성분(공통규칙 2.5)이 2개 이상 제품에 있음 (functional.py)
    - 🟡 partial = 전성분이 없거나 검수가 안 끝나 분석에서 뺀 제품이 있음. 성분 미연결은 missing에만 적음
    - 공통 성분(정제수 등)은 판정에 쓰지 않고 common_ingredients에 그대로 보여 줌 (화면은 접기)
    - verified_tags: 셀 기능성 태그. None이면 모든 태그 (analyze_routine이 설정에 따라 넘김)
    - ingredient_tags: 성분 번호 → 기능성 태그 (repository.select_ingredient_tags). 화면용 묶음(groups)에만 쓰고 판정은 안 바꿈
    """
    records, missing = [], []
    by_ingredient = defaultdict(set)
    names = {}
    for fact in facts:
        product = fact["product"]
        pid = product["product_id"]
        included = bool(fact["ingredients_raw"]) and product["verification_status"] not in ("unverifiable", "manual_review")
        # ingredients: 결과 화면에서 전성분을 원문 순서 그대로 보여 주고 공통 성분만 표시하는 데 쓴다 (API 응답에는 안 나감)
        records.append({"product": product, "product_version": fact["product_version"], "included": included,
                        "ingredients": [{"ingredient_id": i["ingredient_id"] if i["mapping_status"] == "mapped" else None,
                                         "raw_ingredient_name": i["raw_ingredient_name"],
                                         "is_functional_ingredient": bool(i.get("is_functional_ingredient"))}
                                        for i in fact["ingredients"]] if fact["ingredients_raw"] else [],
                        # 태그가 없을 때 "등록 없음"(확인함)과 "확인 전"을 나눠 보여 주는 데 쓴다 (공통규칙 1.5)
                        "functional_check_status": fact.get("functional_check_status"),
                        # 분석 당시의 제품 출처를 결과와 함께 보존해요.
                        "source": fact.get("source"),
                        "functional_checked_at": fact.get("functional_checked_at"),
                        # 기능성 번호 → 식약처 보고번호·심사 품목번호 (화면의 "✓ 등록" 근거. API 응답에는 안 나감)
                        "report_nos": {t["function_id"]: t["mfds_report_nos"] for t in fact.get("functional_tags", [])
                                       if t.get("mfds_report_nos")},
                        # 12-18 J-10: 알레르기 유발 성분·향료·오일류 표기 (비교 표와 동일)
                        "allergens": fact.get("allergens", []),
                        "fragrance_status": fact.get("fragrance_status"),
                        "fragrance_names": fact.get("fragrance_names", []),
                        "oil_ingredients": fact.get("oil_ingredients")})
        if not fact["ingredients_raw"]:
            missing.append({"product_id": pid, "reason": "ingredients_missing", "detail": "전성분 정보가 없어 비교하지 못했어요."})
        if product["verification_status"] in ("unverifiable", "manual_review"):
            missing.append({"product_id": pid, "reason": "product_unverified", "detail": "제품 검수가 완료되지 않아 비교에서 제외했어요."})
        if not included:
            continue
        unconfirmed = []
        for ingredient in fact["ingredients"]:
            iid = ingredient["ingredient_id"]
            if ingredient["mapping_status"] != "mapped" or iid is None:
                unconfirmed.append(ingredient["raw_ingredient_name"])
                continue
            by_ingredient[iid].add(pid)
            names[iid] = ingredient["standard_name"]
        if unconfirmed:
            missing.append({"product_id": pid, "reason": "mapping_unconfirmed", "detail": "표준 성분으로 확인하지 못했어요: " + ", ".join(unconfirmed)})
    count = sum(r["included"] for r in records)
    if count < 2:
        missing.append({"product_id": None, "reason": "routine_empty" if not facts else "not_enough_products",
                        "detail": "고른 루틴에 제품이 없어요." if not facts else "비교 가능한 제품이 2개 미만이에요."})
    items = [{"ingredient_id": iid, "standard_name": names[iid], "product_ids": sorted(pids)}
             for iid, pids in sorted(by_ingredient.items()) if len(pids) >= 2]
    functional = functional_overlap(facts, verified_tags)
    single_tags = single_product_tags(facts, verified_tags)
    groups, ungrouped = group_by_tag(functional["tags"], single_tags, functional["ingredients"], ingredient_tags)
    excluded = any(not r["included"] for r in records)
    status = "pending" if count < 2 else "partial" if excluded else "overlap_found" if functional["found"] else "no_overlap"
    common_status = status if status in ("pending", "partial") else "overlap_found" if items else "no_overlap"
    return {"products": records, "result_status": status, "common_ingredients": {"status": common_status, "items": items},
            "functional_overlap": {"status": status, "items": functional["tags"], "ingredients": functional["ingredients"],
                                   "single_items": single_tags, "groups": groups, "ungrouped_ingredients": ungrouped},
            "general_overlap": None, "missing": missing}


def _routine_steps(db: Session, user_id: int, routine_type: str) -> list[dict]:
    norm_rt = vanity.normalize_routine_type(routine_type)
    routines = vanity.get_vanity(db, user_id)["routines"]
    target = next((r for r in routines if r["routine_type"] == norm_rt), None)
    if target is None:
        raise AppError("INVALID_REQUEST")
    return target["steps"]


def _verified_tags(db: Session, facts: list[dict]) -> set[tuple[int, str]] | None:
    """루틴 분석에서 셀 기능성 태그. 발표판 스위치(config)가 꺼져 있으면 None = 모든 태그."""
    if not FUNCTIONAL_TAGS_VERIFIED_ONLY:
        return None
    return repository.select_verified_claims(db, [f["product"]["product_id"] for f in facts])


def _extract_tag_name(item: dict | str) -> str:
    if isinstance(item, dict):
        return item.get("function_name") or item.get("function_id") or ""
    return str(item)


def build_routine_summary(routine_report: dict) -> dict:
    """2.6 루틴 분석 결과 상단 요약 3줄 생성."""
    functional = routine_report.get("functional_overlap") or {}
    raw_overlap_tags = functional.get("items") or []
    raw_single_tags = functional.get("single_items") or []

    overlap_tag_names = [_extract_tag_name(t) for t in raw_overlap_tags if _extract_tag_name(t)]
    single_tag_names = [_extract_tag_name(t) for t in raw_single_tags if _extract_tag_name(t)]

    all_routine_tags = sorted(set(overlap_tag_names + single_tag_names))
    missing = routine_report.get("missing") or []

    # 1. 겹치는 것
    if overlap_tag_names:
        overlap_str = ", ".join(sorted(set(overlap_tag_names)))
        line_overlap = f"{overlap_str} 기능성이 2개 이상 제품에 겹쳐 있어요."
    else:
        line_overlap = "기능성 성분이나 효능이 겹치는 제품은 없어요."

    # 2. 루틴에 있는 기능성
    if all_routine_tags:
        routine_tags_str = ", ".join(all_routine_tags)
        line_tags = f"현재 루틴에는 {routine_tags_str} 기능성이 포함되어 있어요."
    else:
        line_tags = "현재 루틴에 등록된 기능성 성분이 없어요."

    # 3. 확인 못 한 것
    unverified_lines = []
    if missing:
        unverified_lines.append("일부 제품의 전성분 또는 고시 정보를 완전히 확인하지 못했어요.")
    unverified_lines.append("함량·제형·사용감까지 같다는 뜻은 아니에요.")

    return {
        "overlap": line_overlap,
        "features": line_tags,
        "unverified": unverified_lines,
    }


def build_replace_summary(before_report: dict, after_report: dict) -> dict:
    """2.6 교체 분석 결과 '이번 교체로 달라진 정보' 요약 생성."""
    b_func = before_report.get("functional_overlap") or {}
    a_func = after_report.get("functional_overlap") or {}

    b_overlap = [_extract_tag_name(t) for t in (b_func.get("items") or []) if _extract_tag_name(t)]
    b_single = [_extract_tag_name(t) for t in (b_func.get("single_items") or []) if _extract_tag_name(t)]
    b_all = set(b_overlap + b_single)

    a_overlap = [_extract_tag_name(t) for t in (a_func.get("items") or []) if _extract_tag_name(t)]
    a_single = [_extract_tag_name(t) for t in (a_func.get("single_items") or []) if _extract_tag_name(t)]
    a_all = set(a_overlap + a_single)

    added_tags = sorted(a_all - b_all)
    removed_tags = sorted(b_all - a_all)

    b_overlap_cnt = len(b_overlap)
    a_overlap_cnt = len(a_overlap)

    line_added = f"새로 생기는 기능성: {', '.join(added_tags)}" if added_tags else "새로 추가되는 기능성은 없어요."
    line_removed = f"빠지는 기능성: {', '.join(removed_tags)}" if removed_tags else "이번 교체로 빠지는 기능성은 없어요."
    
    if a_overlap_cnt > b_overlap_cnt:
        line_overlap_change = f"겹치는 기능성이 {b_overlap_cnt}개에서 {a_overlap_cnt}개로 늘어나요."
    elif a_overlap_cnt < b_overlap_cnt:
        line_overlap_change = f"겹치는 기능성이 {b_overlap_cnt}개에서 {a_overlap_cnt}개로 줄어들어요."
    else:
        line_overlap_change = f"겹치는 기능성 개수({a_overlap_cnt}개)에는 변화가 없어요."

    return {
        "added": line_added,
        "removed": line_removed,
        "overlap_change": line_overlap_change,
        "unverified": ["함량·제형·개인 피부 반응에 따라 차이가 있을 수 있어요."],
    }


def analyze_routine(db: Session, user_id: int, routine_type: str) -> dict:
    steps = _routine_steps(db, user_id, routine_type)
    pids = []
    for s in steps:
        if s.get("products"):
            pids.extend([p["product_id"] for p in s["products"]])
        elif s.get("product"):
            pids.append(s["product"]["product_id"])
    facts = products.get_product_facts_many(db, pids)
    verified = _verified_tags(db, facts)
    report = overlap_report(facts, verified, repository.select_ingredient_tags(db))
    result = {"created_at": now_iso(), "analysis_type": "routine", "routine_type": routine_type,
              "replacement": None,
              "routine_report": report,
              "summary": build_routine_summary(report),
              "replaced_report": None,
              "pair_comparison": None, "data_version": DATA_VERSION, "rule_version": RULE_VERSION}
    return repository.save(db, "analysis", user_id, result)


def analyze_replace(db: Session, user_id: int, routine_type: str, category: str, new_product_id: int) -> dict:
    """4-9 루틴 분석 #1·#2·#3: 루틴의 한 단계 제품 A를 새 제품 B로 바꿔 보면.

    - 실제 루틴은 바꾸지 않는다. #1 지금 루틴, #2 A 대신 B를 넣은 루틴(#1과 같은 판정, 결정표 J1),
      #3 A·B 두 제품만 나란히 (제품 간 비교 표와 같은 모양, A가 기준).
    - B는 화장대에 없어도 된다. B의 카테고리는 바꿀 단계와 같아야 한다.
    """
    if category not in ROUTINE_STEPS:
        raise AppError("INVALID_REQUEST")
    steps = _routine_steps(db, user_id, routine_type)
    if sum(s["product"] is not None for s in steps) < 2:
        raise AppError("INVALID_REQUEST", "제품 1개를 더 추가해 주세요." if any(s["product"] for s in steps)
                       else "루틴에 제품을 2개 이상 추가해 주세요.")
    step = next(s for s in steps if s["category"] == category)
    all_facts = products.get_product_facts_many(db, [new_product_id, *[s["product"]["product_id"] for s in steps if s["product"]]])
    after = all_facts[0]  # 없는 제품이면 PRODUCT_NOT_FOUND
    if step["product"] is None or after["product"]["category"] != category \
            or after["product"]["product_id"] == step["product"]["product_id"]:
        raise AppError("INVALID_REQUEST")
    facts = all_facts[1:]
    before = next(f for f in facts if f["product"]["product_id"] == step["product"]["product_id"])
    replaced = [after if f is before else f for f in facts]  # 같은 단계 자리에 B
    verified = _verified_tags(db, facts + [after])
    ingredient_tags = repository.select_ingredient_tags(db)
    pair = [before, after]
    routine_rep = overlap_report(facts, verified, ingredient_tags)
    replaced_rep = overlap_report(replaced, verified, ingredient_tags)
    result = {"created_at": now_iso(), "analysis_type": "replace", "routine_type": routine_type,
              "replacement": {"category": category, "before_product": before["product"], "after_product": after["product"]},
              "routine_report": routine_rep,
              "replaced_report": replaced_rep,
              "summary": build_replace_summary(routine_rep, replaced_rep),
              "pair_comparison": {"base_product_id": before["product"]["product_id"], "columns": pair,
                                  "shared_ingredient_ids": shared_ingredient_ids(pair)},
              "data_version": DATA_VERSION, "rule_version": RULE_VERSION}
    return repository.save(db, "analysis", user_id, result)


def get_result(db: Session, kind: str, user_id: int, record_id: int) -> dict:
    if kind not in ("analysis", "comparison"):
        raise AppError("INVALID_REQUEST")
    result = repository.get(db, kind, user_id, record_id)
    if result is None:
        raise AppError("ANALYSIS_NOT_FOUND" if kind == "analysis" else "COMPARISON_NOT_FOUND")
    if kind == "comparison" and "columns" in result:
        pids = [
            col["product"]["product_id"]
            for col in result["columns"]
            if isinstance(col, dict) and "product" in col and "product_id" in col["product"]
        ]
        if pids:
            latest_logs = products.get_latest_usage_logs_for_products(db, user_id, pids)
            for col in result["columns"]:
                if isinstance(col, dict) and "product" in col:
                    pid = col["product"].get("product_id")
                    if pid:
                        col["my_latest_usage_log"] = latest_logs.get(pid)
    return result


def delete_history_item(db: Session, kind: str, user_id: int, record_id: int) -> None:
    if kind not in ("analysis", "comparison"):
        raise AppError("INVALID_REQUEST")
    deleted = repository.delete(db, kind, user_id, record_id)
    if not deleted:
        raise AppError("ANALYSIS_NOT_FOUND" if kind == "analysis" else "COMPARISON_NOT_FOUND")


def list_history(db: Session, user_id: int, limit: int = 50) -> list[dict]:
    analysis_rows = repository.list_by_user(db, "analysis", user_id, limit=limit)
    comparison_rows = repository.list_by_user(db, "comparison", user_id, limit=limit)

    items = []
    for row in analysis_rows:
        data = json.loads(row["result_json"]) if row.get("result_json") else {}
        product_names = [
            p["product"]["product_name"]
            for p in data.get("routine_report", {}).get("products", [])
            if p.get("product", {}).get("product_name")
        ]
        routine_type = row.get("routine_type") or data.get("routine_type")
        routine_label = ROUTINE_LABELS.get(routine_type, "루틴")
        analysis_type = row.get("analysis_type") or data.get("analysis_type")
        if analysis_type == "replace":
            replacement = data.get("replacement") or {}
            old_name = replacement.get("before_product", {}).get("product_name", "")  # API 4-8 이름
            new_name = replacement.get("after_product", {}).get("product_name", "")
            if old_name and new_name:
                title = f"{routine_label} 분석 ({old_name} → {new_name})"
            else:
                title = f"{routine_label} 분석"
        else:
            title = f"{routine_label} 분석"

        items.append({
            "kind": "analysis",
            "id": row["id"],
            "created_at": row["created_at"],
            "title": title,
            "product_names": product_names,
            "url": f"/analysis/{row['id']}",
        })

    for row in comparison_rows:
        data = json.loads(row["result_json"]) if row.get("result_json") else {}
        product_names = [
            c["product"]["product_name"]
            for c in data.get("columns", [])
            if c.get("product", {}).get("product_name")
        ]
        items.append({
            "kind": "comparison",
            "id": row["id"],
            "created_at": row["created_at"],
            "title": "제품 간 비교",
            "product_names": product_names,
            "url": f"/compare/{row['id']}",
        })

    items.sort(key=lambda x: (x["created_at"], x["id"]), reverse=True)
    return items[:limit]

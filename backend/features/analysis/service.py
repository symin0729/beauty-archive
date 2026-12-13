"""공통 성분은 표준 성분 ID로 계산. 결과는 저장한 그대로 다시 보여 준다."""

from collections import defaultdict
import json
from sqlalchemy.orm import Session
from backend.common.clock import now_iso
from backend.common.errors import AppError
from backend.config import DATA_VERSION, RULE_VERSION, ROUTINE_TYPES, ROUTINE_LABELS
from backend.features.products import service as products
from backend.features.vanity import service as vanity
from backend.features.analysis import repository


def compare(db: Session, user_id: int, base_product_id: int, product_ids: list[int]) -> dict:
    if not 1 <= len(product_ids) <= 2 or len(set(product_ids)) != len(product_ids) or base_product_id in product_ids:
        raise AppError("INVALID_REQUEST")
    columns = [products.get_product_facts(db, pid) for pid in [base_product_id, *product_ids]]
    result = {"created_at": now_iso(), "base_product_id": base_product_id, "columns": columns,
              "shared_ingredient_ids": shared_ingredient_ids(columns),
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


def overlap_report(facts: list[dict]) -> dict:
    """AC-04·AC-09·AC-14: 제품별 중복 제거, 미매핑·제외 범위를 보존."""
    records, missing = [], []
    by_ingredient = defaultdict(set)
    names = {}
    for fact in facts:
        product = fact["product"]
        pid = product["product_id"]
        included = bool(fact["ingredients_raw"]) and product["verification_status"] not in ("unverifiable", "manual_review")
        records.append({"product": product, "product_version": fact["product_version"], "included": included})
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
    status = "pending" if count < 2 else "partial" if missing else "overlap_found" if items else "no_overlap"
    return {"products": records, "result_status": status, "common_ingredients": {"status": status, "items": items},
            "functional_overlap": {"status": "pending", "items": []}, "general_overlap": None, "missing": missing}


def analyze_routine(db: Session, user_id: int, routine_type: str) -> dict:
    if routine_type not in ROUTINE_TYPES:
        raise AppError("INVALID_REQUEST")
    routine = next(r for r in vanity.get_vanity(db, user_id)["routines"] if r["routine_type"] == routine_type)
    facts = [products.get_product_facts(db, s["product"]["product_id"]) for s in routine["steps"] if s["product"]]
    result = {"created_at": now_iso(), "analysis_type": "routine", "routine_type": routine_type,
              "replacement": None, "routine_report": overlap_report(facts), "replaced_report": None,
              "pair_comparison": None, "data_version": DATA_VERSION, "rule_version": RULE_VERSION}
    return repository.save(db, "analysis", user_id, result)


def get_result(db: Session, kind: str, user_id: int, record_id: int) -> dict:
    if kind not in ("analysis", "comparison"):
        raise AppError("INVALID_REQUEST")
    result = repository.get(db, kind, user_id, record_id)
    if result is None:
        raise AppError("ANALYSIS_NOT_FOUND" if kind == "analysis" else "COMPARISON_NOT_FOUND")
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
            old_name = replacement.get("replaced_product", {}).get("product_name", "")
            new_name = replacement.get("new_product", {}).get("product_name", "")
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

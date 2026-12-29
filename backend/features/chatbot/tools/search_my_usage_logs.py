"""도구 ⑤ search_my_usage_logs — 내 사용 기록 조회 및 요약 (v2 V5, 명세서 §4.3.5).

- 사용자가 과거에 남긴 제품 사용 기록(별점, 다시 살 생각, 사용감 태그, 기록 날짜, 계절)을 조회한다.
- "이 크림 전에 어땠어?", "예전에 썼을 때 어땠지?", "내 기록 알려줘" 같은 질문에 쓴다.
- 개인 건강·질환 정보 보호 원칙(D7)에 따라 메모(memo)는 조회하거나 반환하지 않는다.
- 제품 결정: 되묻기 선택 제품 > 질문 속 제품명 > 보고 있는 화면 제품.
  특정되지 않고 내 기록이 있으면 최근 기록 제품 목록으로 되묻는다.
"""

import json
import re
from sqlalchemy.orm import Session

from backend.features.chatbot.tools import get_product_ingredients
from backend.features.products import repository as products_repo

SPEC = {
    "name": "search_my_usage_logs",
    "description": (
        "사용자가 과거에 남긴 제품 사용 기록(별점, 다시 살 생각, 사용감 태그, 기록 날짜, 계절)을 조회한다. "
        "'이 크림 전에 어땠어?', '예전에 썼을 때 어땠지?' 같은 사용 경험 회상 질문에 쓴다. "
        "건강 정보 보호를 위해 메모는 조회하거나 답변에 포함하지 않는다."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "product_id": {"type": "integer"},
            "product_name": {"type": "string", "description": "질문 속 제품명·브랜드"},
        },
        "required": [],
    },
}

INTENT_LABELS = {
    "yes": "있어요",
    "maybe": "고민돼요",
    "no": "없어요",
}


def sanitize_log(row: dict) -> dict:
    """메모를 철저히 제외하고 사용감 태그와 라벨을 정리합니다."""
    raw_tags = row.get("feel_tags")
    tags: list[str] = []
    if isinstance(raw_tags, list):
        tags = raw_tags
    elif isinstance(raw_tags, str) and raw_tags.strip():
        try:
            parsed = json.loads(raw_tags)
            if isinstance(parsed, list):
                tags = parsed
        except (json.JSONDecodeError, TypeError):
            tags = []

    intent = row.get("repurchase_intent") or ""
    intent_label = INTENT_LABELS.get(intent, intent)

    rec_date = row.get("recorded_date")
    year, month, day = None, None, None
    if rec_date and isinstance(rec_date, str):
        parts = rec_date.split("-")
        if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
            year = int(parts[0])
            month = int(parts[1])
        if len(parts) == 3 and parts[2].isdigit():
            day = int(parts[2])

    return {
        "log_id": row["log_id"],
        "product_id": row["product_id"],
        "rating": row.get("rating"),
        "repurchase_intent": intent,
        "repurchase_intent_label": intent_label,
        "feel_tags": tags,
        "recorded_date": rec_date,
        "year": year,
        "month": month,
        "day": day,
        "season": row.get("season"),
    }


def run(
    db: Session,
    user_id: int | None,
    product_id: int | None = None,
    message: str = "",
    target_product_id: int | None = None,
    **kwargs,
) -> dict:
    if user_id is None:
        return {
            "ok": False,
            "error_code": "LOGIN_REQUIRED",
            "message": "내 사용 기록은 로그인한 뒤 확인할 수 있어요.",
        }

    # 제품 결정
    resolved_pid: int | None = None
    source = "screen"

    if target_product_id is not None:
        resolved_pid = target_product_id
        source = "picked"
    else:
        resolved = get_product_ingredients.resolve(db, message, product_id, None, user_id)
        if "candidates" in resolved:
            return {
                "ok": False,
                "error_code": "ASK_BACK",
                "candidates": resolved["candidates"],
            }
        if resolved.get("product_id") is not None:
            resolved_pid = resolved["product_id"]
            source = resolved.get("source", "name")

    if resolved_pid is None:
        # 화면 제품도 없고 질문 속 브랜드 검색도 안 됐을 때:
        # 사용자가 기록을 남긴 제품 목록에서 질문 속 단어와 일치하는 제품이 1개면 바로 선택
        recent = products_repo.find_recent_products_with_usage_logs(db, user_id, limit=8)
        compact_msg = re.sub(r"\s+", "", message).lower()
        matched = [
            r for r in recent
            if re.sub(r"\s+", "", r["product_name"]).lower() in compact_msg
            or (len(r["product_name"]) >= 2 and re.sub(r"\s+", "", r["product_name"]).lower() in compact_msg)
        ]
        if len(matched) == 1:
            resolved_pid = matched[0]["product_id"]
            source = "name"
        elif recent:
            return {
                "ok": False,
                "error_code": "ASK_BACK",
                "candidates": [
                    {"product_id": r["product_id"], "label": f"{r['brand']} {r['product_name']}"}
                    for r in recent
                ],
                "is_recent": True,
            }
        else:
            return {
                "ok": False,
                "error_code": "NO_LOGS_YET",
                "message": "아직 남겨진 사용 기록이 없어요. 제품 상세 화면에서 첫 기록을 남겨 보세요.",
            }


    p = products_repo.select_product(db, resolved_pid)
    pname = (p.get("clean_name") or p.get("product_name") or "") if p else ""
    brand = p.get("brand") or "" if p else ""

    raw_logs = products_repo.find_usage_logs_by_user_and_product(db, user_id, resolved_pid)
    logs = [sanitize_log(r) for r in raw_logs]

    return {
        "ok": True,
        "product": {
            "product_id": resolved_pid,
            "brand": brand,
            "name": f"{brand} {pname}".strip(),
            "clean_name": pname,
        },
        "product_source": source,
        "log_count": len(logs),
        "logs": logs,
    }

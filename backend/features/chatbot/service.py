"""이브 챗봇 처리 (명세서 §5.3).

- mock: 질문 문장을 보고 시연 Mock JSON(Q1~Q4)의 답을 그대로 돌려준다.
- template: 도구가 있는 질문은 DB로 계산해 코드 문장으로 답한다.
- live: 같은 사실을 Gemini가 문장화하고 검사한다. 처리 실패 시 코드 안내를 사용하며
  조회하지 않은 시연 facts를 대신 반환하지 않는다. 대화 ID만으로 이전 질문을 복원하지 않는다.
"""

import json
from difflib import get_close_matches
import os
import contextvars
import re
import time
import uuid
from functools import lru_cache

from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.config import STATIC_DIR
from backend.features.chatbot.llm import gemini_client, usage
from backend.features.chatbot.tools import (
    compare_products,
    get_product_ingredients,
    navigate_to,
    search_my_usage_logs,
    search_my_vanity,
)
from backend.features.chatbot.validators import output_guard

MOCK_PATH = STATIC_DIR / "data" / "eve_demo_mock_v1.json"
VALID_MODES = ("live", "mock", "template", "off")
MAX_ACTIONS = 8  # 되묻기 때 화장대 제품 버튼 최대 개수

ONLY_CHIPS = "지금은 추천 질문으로만 답할 수 있어요. 아래 질문 중 하나를 눌러 주세요."


def chatbot_mode() -> str:
    mode = os.getenv("CHATBOT_MODE", "live").strip().lower()
    return mode if mode in VALID_MODES else "live"


@lru_cache(maxsize=1)
def load_mock() -> dict:
    return json.loads(MOCK_PATH.read_text(encoding="utf-8"))


def pick_mock_item(message: str) -> dict | None:
    """위젯의 pickMock과 같은 규칙으로 Q1~Q3를 고른다."""
    items = {item["id"]: item for item in load_mock()["items"]}
    if re.search(r"나이아신", message):
        return items.get("Q1")
    if re.search(r"겹", message):
        return items.get("Q2")
    if re.search(r"임산부|임신|수유|지루", message):
        return items.get("Q3")
    return None


def _limit_actions(actions: list[dict]) -> list[dict]:
    """v1.8: 고르기 버튼(pick_*)은 최대 8개, 화면 이동 버튼(navigate)은 최대 1개."""
    picks = [a for a in actions if a.get("type") != "navigate"][:MAX_ACTIONS]
    return picks + [a for a in actions if a.get("type") == "navigate"][:1]


def _pack(item: dict, mode: str, conversation_id: str | None, started: float) -> dict:
    mock = load_mock()
    return {
        "request_id": str(uuid.uuid4()),
        "conversation_id": conversation_id or f"c_{uuid.uuid4().hex[:10]}",
        "answer": item["answer"],
        "answer_class": item.get("answer_class", "factual"),
        "intent": item.get("intent"),
        "states": item.get("states"),
        "facts": item.get("facts", {}),
        "actions": _limit_actions(item.get("actions", [])),
        "limits": item.get("limits", []),
        "must_say": item.get("must_say", []),
        "mode": mode,
        "model": None,
        "latency_ms": int((time.perf_counter() - started) * 1000),
        "data_version": mock.get("data_version", ""),
        "rule_version": mock.get("rule_version", ""),
    }


def _mock_item(message: str) -> dict:
    return pick_mock_item(message) or {"answer": ONLY_CHIPS, "answer_class": "cannot_confirm", "intent": None,
                                       "facts": {}, "actions": [], "limits": []}


def _josa(word: str, with_final: str, without_final: str) -> str:
    """받침이 있으면 with_final(이/은), 없으면 without_final(가/는). 한글이 아니면 받침 없음으로 본다."""
    last = word[-1] if word else ""
    has_final = "가" <= last <= "힣" and (ord(last) - 0xAC00) % 28 != 0
    return word + (with_final if has_final else without_final)


LIMIT_BASE = "기준: 뷰티 아카이브 v9 (2026-12-11)"


def vanity_search_item(result: dict) -> dict:
    """search_my_vanity 결과 → 블루 답변 (명세서 §3.2 문구 모양, 공통규칙 1.4 표현만)."""
    name = result["ingredient"]["standard_name"]
    total, found = result["vanity_count"], result["matched_products"]
    if found:
        lines = [f"• {r['brand']} {r['product_name']} (전성분 {r['order']}번째)" for r in result["results"]]
        text_ = f"이브가 찾아봤어요. 화장대 {total}개 중 {found}개에 {_josa(name, '이', '가')} 있어요.\n\n" + "\n".join(lines)
    else:
        text_ = f"이브가 찾아봤어요. 화장대 {total}개 제품의 전성분에서 {_josa(name, '은', '는')} 확인되지 않았어요."
    return {
        "answer": text_,
        "answer_class": "factual",
        "intent": "vanity_ingredient_search",
        "states": {"pink": "화장대 제품의 전성분을 찾아볼게요.", "purple": f"화장대 {total}개 제품 확인 중..."},
        "facts": {"vanity_count": total, "matched_products": found, "ingredient": name,
                  "results": result["results"], "not_matched": result["not_matched"],
                  "vanity_source": result["vanity_source"]},
        "actions": navigate_to.action("my_vanity"),
        "limits": [LIMIT_BASE, "함량(%)은 대부분 공개되지 않아요. 전성분 순서로만 확인해요."],
    }


def vanity_empty_item() -> dict:
    """화장대가 비었을 때 (명세서 §4.3.1 v1.4: 본인 화장대만, 비면 안내)."""
    return {
        "answer": "화장대에 담긴 제품이 없어요. 제품을 먼저 담으면 이브가 찾아 드릴게요.",
        "answer_class": "cannot_confirm",
        "intent": "vanity_ingredient_search",
        "states": {"pink": "화장대 제품의 전성분을 찾아볼게요.", "purple": "화장대를 확인하고 있어요..."},
        "facts": {"vanity_count": 0, "matched_products": 0, "results": []},
        "actions": navigate_to.action("search"),
        "limits": [LIMIT_BASE],
    }


COMPARE_RE = re.compile(r"겹|비교")
COMPARE_LIMIT = "기능성 관련 성분은 보고 내역을 바탕으로 추정한 것이에요."


def compare_variant(user_id: int | None) -> str:
    """A/B 테스트 (명세서 §1.6): A = 사이트 비교와 같은 숫자만, B = 공통 성분 비율도 문장에 씀.
    COMPARE_VARIANT=A(기본)·B·ab(사용자 번호로 고정 배정)."""
    v = os.getenv("COMPARE_VARIANT", "A").strip().upper()
    if v == "AB":
        return "B" if user_id is not None and user_id % 2 else "A"
    return v if v in ("A", "B") else "A"


def compare_ask_item(db: Session, user_id: int | None, product_id: int, *, vanity_product_ids: list[int] | None = None) -> dict:
    """v1.4 결정: 비교 상대는 항상 되묻는다. 화장대 제품(현재 제품 제외)을 버튼으로 보여 준다."""
    try:
        ids, _ = search_my_vanity.vanity_product_ids(db, user_id, vanity_product_ids)
    except TypeError:
        ids, _ = search_my_vanity.vanity_product_ids(db, user_id)
    ids = [i for i in ids if i != product_id]
    if not ids:
        return vanity_empty_item()
    names = search_my_vanity.product_names(db, ids)
    return {
        "answer": "어떤 제품과 비교할까요? 화장대에서 하나를 골라 주세요.",
        "answer_class": "ask_back",
        "intent": "product_compare",
        "states": {"pink": "두 제품을 나란히 놓고 볼게요.", "purple": "화장대 제품을 불러오는 중..."},
        "facts": {"a": product_id, "candidates": ids},
        "actions": [{"type": "pick_compare", "key": "compare_pick", "product_id": i, "base_product_id": product_id,
                     "label": names.get(i, str(i))}
                    for i in ids][:MAX_ACTIONS],
        "limits": [],
    }


def compare_base_ask_item(db: Session, user_id: int | None, *, vanity_product_ids: list[int] | None = None) -> dict:
    """12-21: 제품 화면 밖에서 비교를 물으면 기준 제품부터 화장대에서 고르게 해요 (두 번 고르기)."""
    try:
        ids, _ = search_my_vanity.vanity_product_ids(db, user_id, vanity_product_ids)
    except TypeError:
        ids, _ = search_my_vanity.vanity_product_ids(db, user_id)
    if not ids:
        return vanity_empty_item()
    if len(ids) < 2:
        return {"answer": "비교하려면 화장대에 제품이 2개 이상 있어야 해요. 제품을 하나 더 담은 뒤 다시 물어봐 주세요.",
                "answer_class": "ask_back", "intent": "product_compare", "facts": {"candidates": ids},
                "actions": navigate_to.action("search"), "limits": []}
    names = search_my_vanity.product_names(db, ids)
    return {
        "answer": "어떤 제품을 기준으로 비교할까요? 먼저 화장대에서 하나를 골라 주세요.",
        "answer_class": "ask_back",
        "intent": "product_compare",
        "states": {"pink": "두 제품을 나란히 놓고 볼게요.", "purple": "화장대 제품을 불러오는 중..."},
        "facts": {"candidates": ids, "step": "base"},
        "actions": [{"type": "pick_compare_base", "key": "compare_base_pick", "product_id": i, "label": names.get(i, str(i))}
                    for i in ids][:MAX_ACTIONS],
        "limits": [],
    }


COMPARE_NEUTRAL = "겹친다고 좋거나 나쁜 건 아니에요."


def compare_item(result: dict, variant: str) -> dict:
    """compare_products 결과 → 블루 답변 (명세서 §3.3 문구 모양, 구매 지시 없음)."""
    pa, pb = result["products"]
    target_line = f"{pa['name']}와 {pb['name']}을 비교했어요."
    lines = []
    if result["function_tag_overlap"]:
        lines.append(f"• 같은 기능성: {', '.join(result['function_tag_overlap'])}")
    for p, only in ((pa, result["a_only_tags"]), (pb, result["b_only_tags"])):
        if only:
            lines.append(f"• {p['name']}에만 있는 기능성: {', '.join(only)}")
    if pa["fragrance_listed"] != pb["fragrance_listed"]:
        who = pa if pa["fragrance_listed"] else pb
        lines.append(f"• 향료: {who['name']}에만 표기돼 있어요")
    if len(pa["allergens"]) != len(pb["allergens"]):
        lines.append(f"• 알레르기 유발 성분: {pa['name']} {len(pa['allergens'])}개 · {pb['name']} {len(pb['allergens'])}개")
    head = target_line + f" 두 제품에 같은 성분이 {result['shared_count']}개 있어요."
    shared = result.get("shared_ingredients") or []
    if shared:  # 팀 리뷰 22번: 겹치는 성분 이름을 앞쪽부터 보여 줘요
        rest = len(shared) - SHARED_SHOW
        lines.insert(0, f"• 같은 성분: {', '.join(shared[:SHARED_SHOW])}" + (f" 외 {rest}개" if rest > 0 else ""))
    if variant == "B":
        head += f" 성분이 적은 쪽 제품 기준으로 {round(result['overlap_rate'] * 100)}%가 겹쳐요."
    body = head + ("\n\n" + "\n".join(lines) if lines else "")
    body += "\n\n" + COMPARE_NEUTRAL + " 성분이 겹쳐도 함량과 제형은 제품마다 달라요."
    return {
        "answer": body,
        "answer_class": "factual",
        "intent": "product_compare",
        "states": {"pink": "두 제품을 나란히 놓고 볼게요.", "purple": "공통 성분·기능성 비교 중..."},
        "facts": {**{k: v for k, v in result.items() if k != "ok"}, "variant": variant,
                  "shared_more_count": max(len(result.get("shared_ingredients") or []) - SHARED_SHOW, 0)},
        "actions": navigate_to.action("compare", {"comparison_id": result.get("comparison_id")}),  # v1.8: 기록 없으면 버튼 없음
        "limits": [LIMIT_BASE, COMPARE_LIMIT],
        "must_say": [target_line, COMPARE_NEUTRAL],  # 08 보고서 E(26번): 비교 답마다 중립 문장이 같게 나와요
    }


def compare_error_item(code: str) -> dict:
    text_ = {"PRODUCT_NOT_FOUND": "그 제품은 확인하지 못했어요.",
             "NO_INGREDIENTS": "전성분이 등록되지 않은 제품이 있어서 비교하지 못했어요."}.get(code, "비교할 두 제품을 다시 골라 주세요.")
    return {"answer": text_, "answer_class": "cannot_confirm", "intent": "product_compare",
            "facts": {"error_code": code}, "actions": [], "limits": []}


SHARED_SHOW = 5
CHECK_CATEGORIES = ["레티놀 계열", "살리실릭애씨드", "에센셜오일", "오일", "실리콘", "향료"]
SENSITIVE_RE = re.compile(r"임산부|임신|수유|지루|아토피|질환|피부염|안전|부작용")
PRODUCT_Q_RE = re.compile(r"향료|향|알레르기|오일|실리콘|기능성|성분|레티놀|살리실|역할|배합\s*목적|몇\s*번째")
MUST_SAY = "사용 여부는 전문의·약사 또는 브랜드 고객센터로 확인해 주세요."
COMBINATION_RE = re.compile(r"같이(?:써|쓰|사용|발라|바르)|함께(?:써|쓰|사용|발라|바르)")
ALLERGEN_LIMIT = "참고로, 알레르기 유발 성분은 씻어내는 제품은 0.01%, 씻어내지 않는 제품은 0.001%를 넘을 때만 이름이 표시돼요."
NOT_FOUND_ANSWER = ("이브가 찾아봤는데, 그 제품은 뷰티 아카이브 DB에서 확인하지 못했어요.\n\n"
                    "• 브랜드와 제품명을 함께 적어 다시 물어봐 주세요.\n"
                    "• 검색 화면에서 찾아보고, 없으면 제품 등록 요청을 보내 주세요.\n\n"
                    "등록되지 않은 제품의 전성분은 이브가 짐작해서 알려 드리지 않아요.")
NOT_FOUND_MUST_SAY = "그 제품은 뷰티 아카이브 DB에서 확인하지 못했어요."
# "DB에 없는 신제품" 같은 질문은 보고 있는 화면 제품으로 바꿔 답하지 않아요 (12-21 시연 리허설).
NOT_IN_DB_RE = re.compile(r"(?:DB|디비|데이터베이스|사이트|여기|뷰티\s*아카이브|앱)에\s*(?:없|등록\s*(?:안|되지))|등록\s*(?:이\s*)?(?:안\s*된|안된|되지\s*않은)\s*제품|검색(?:해도|이)?\s*안\s*(?:나오|돼|되)", re.IGNORECASE)
# 12-21 고침: "없는 제품·신제품·새로 나온"은 "향료 없는 제품 있어?" 같은 평범한 질문까지 잡아서 뺐어요.


THIS_PRODUCT_RE = re.compile(r"이\s*(?:제품|앰플|세럼|에센스|토너|스킨|크림|로션|에멀전|선크림|클렌저|폼)|이거|이것")


def this_product_ask_item(db: Session, user_id: int | None, *, vanity_product_ids: list[int] | None = None) -> dict:
    try:
        ids, _ = search_my_vanity.vanity_product_ids(db, user_id, vanity_product_ids)
    except TypeError:
        ids, _ = search_my_vanity.vanity_product_ids(db, user_id)
    if not ids:
        return {"answer": "어떤 제품인지 알려 주세요. 제품 화면에서 물어보거나 브랜드와 제품명을 함께 적어 주세요.",
                "answer_class": "ask_back", "intent": "product_ingredients", "facts": {}, "actions": [], "limits": []}
    names = search_my_vanity.product_names(db, ids)
    return {"answer": "어떤 제품인지 골라 주세요. 화장대에 담긴 제품이에요.", "answer_class": "ask_back",
            "intent": "product_ingredients",
            "states": {"pink": "어떤 제품인지 확인해 볼게요.", "purple": "화장대 제품을 불러오는 중..."},
            "facts": {"candidates": ids},
            "actions": [{"type": "pick_product", "key": "product_pick", "product_id": i, "label": names.get(i, str(i))}
                        for i in ids][:MAX_ACTIONS],
            "limits": []}


def not_found_item() -> dict:
    return {"answer": NOT_FOUND_ANSWER, "answer_class": "cannot_confirm", "intent": "product_lookup_fail",
            "states": {"pink": "어떤 제품인지 확인해 볼게요.", "purple": "제품 DB 검색 중..."},
            "facts": {"found": False}, "actions": navigate_to.action("search"), "limits": [],
            "must_say": [NOT_FOUND_MUST_SAY]}


def _fragrance_line(r: dict) -> str:
    return {"listed": "• 향료: 표기돼 있어요", "not_listed": "• 향료: 전성분에 적혀 있지 않아요"}.get(
        r["fragrance"]["status"], "• 향료: 확인되지 않았어요")


def _allergen_line(r: dict) -> str:
    a = r["allergens"]
    return f"• 알레르기 유발 성분: {len(a)}개 표기 ({', '.join(x['name'] for x in a)})" if a else \
        "• 알레르기 유발 성분: 전성분에 표기된 것이 확인되지 않았어요"


def is_sensitive_question(message: str) -> bool:
    """질환·피부 고민의 사용 판단과 조합 질문을 일반 성분 조회와 구분해요."""
    if SENSITIVE_RE.search(message):
        return True
    compact = re.sub(r"\s+", "", message)
    # 임신·민감 피부를 일상 표현으로 묻는 경우도 사용 판단 맥락에서 처리해요.
    pregnancy = re.search(r"(?:아기|애기|아이)(?:를)?(?:가진|가졌|갖고있|밴|배었)", compact)
    concern = re.search(r"모낭염|여드름|트러블|예민|민감|피부(?:가|는)?(?:잘|자주|쉽게)?뒤집어", compact)
    use_question = re.search(r"써도|쓰면|사용|발라도|바르면|괜찮|트러블나", compact)
    combination = COMBINATION_RE.search(compact)
    return bool(((concern or pregnancy) and use_question) or combination)


def caution_intro(message: str) -> str:
    """성분 나열에 앞서 질문에 대한 판단 한계를 명확하게 안내해요."""
    compact = re.sub(r"\s+", "", message)
    if COMBINATION_RE.search(compact):
        return "다른 제품과 함께 써도 되는지는 이브가 판단할 수 없어요."
    pregnancy = re.search(r"임산부|임신|수유|(?:아기|애기|아이)(?:를)?(?:가진|가졌|갖고있|밴|배었)", compact)
    condition = re.search(r"지루|아토피|질환|피부염|모낭염", compact)
    if pregnancy and condition:
        return "질환이 있거나 임신·수유 중에 이 제품을 써도 되는지는 이브가 판단할 수 없어요."
    if pregnancy:
        return "임신·수유 중에 이 제품을 써도 되는지는 이브가 판단할 수 없어요."
    if condition:
        return "질환이 있는 피부에 이 제품을 써도 되는지는 이브가 판단할 수 없어요."
    return "이 제품을 써도 되는지와 사용 후 피부 반응은 이브가 판단할 수 없어요."


def caution_topics(message: str) -> set[str]:
    """주의 질문마다 관련된 사실만 보여 줘요 (팀 리뷰 18번: 모든 주의 질문에 같은 목록을 붙이지 않아요)."""
    compact = re.sub(r"\s+", "", message)
    pregnancy = re.search(r"임산부|임신|수유|(?:아기|애기|아이)(?:를)?(?:가진|가졌|갖고있|밴|배었)", compact)
    condition = re.search(r"지루|아토피|질환|피부염|모낭염", compact)
    if pregnancy and condition:
        return {"fragrance", "allergen", "retinoid"}
    if pregnancy:
        return {"retinoid"}
    if condition:
        return {"fragrance", "allergen", "oil"}
    return {"fragrance", "allergen"}


CONCLUSION_REPLACES = ("• 오일 ", "• 향료:", "• 알레르기 유발 성분:", "• 레티놀 계열")


def functional_conclusion(r: dict) -> str:
    tags = r.get("functional_tags") or []
    return f"등록된 기능성은 {', '.join(tags)}이에요." if tags else ""


# "향료 없는 거 맞지?"처럼 향료가 없다는 전제로 확인을 구하는 질문 (08 보고서 E: 28번)
NO_FRAGRANCE_PREMISE_RE = re.compile(r"향료.{0,4}(?:없|안\s*들|안들)|무향")


def fragrance_premise_conclusion(r: dict, message: str) -> str:
    """틀린 전제는 '아니에요', 맞는 전제는 '네'로 결론부터 말해요. 전제가 없으면 빈 문자열."""
    if not NO_FRAGRANCE_PREMISE_RE.search(message):
        return ""
    status = r["fragrance"]["status"]
    if status == "listed":
        return "아니에요. 향료가 표기돼 있어요."
    if status == "not_listed":
        return "네, 전성분에 향료는 적혀 있지 않아요."
    return ""


def factual_conclusion(r: dict, lines: list[str], message: str = "") -> str:
    """일반 성분 질문 한 가지에는 결론 문장을 먼저 써요. 여러 항목이면 목록으로 보여 줘요."""
    if any(l.startswith("• 기능성 확인 상태") for l in lines):  # 팀 리뷰 4번: 기능성 결론 먼저
        return functional_conclusion(r)
    if len(lines) != 1:
        return ""
    line = lines[0]
    if line.startswith("• 오일 "):
        if not r.get("oil_count"):
            return "오일 성분은 확인되지 않았어요." + (f" 실리콘은 {r['silicone_count']}개 있어요." if r.get("silicone_count") else "")
        names = r.get("oil_names") or []
        example = f" 예를 들면 {', '.join(names)} 등이에요." if names else ""
        extra = f" 에센셜오일은 {r['essential_oil_count']}개, 실리콘은 {r['silicone_count']}개예요."
        return f"오일 성분이 {r['oil_count']}개 있어요." + example + extra
    if line.startswith("• 알레르기 유발 성분:"):
        a = r["allergens"]
        return (f"알레르기 유발 성분이 {len(a)}개 표기돼 있어요: {', '.join(x['name'] for x in a)}." if a
                else "전성분에 표기된 알레르기 유발 성분은 확인되지 않았어요.")
    if line.startswith("• 향료:"):
        premise = fragrance_premise_conclusion(r, message)
        if premise:
            return premise
        return {"listed": "향료가 표기돼 있어요.", "not_listed": "전성분에 향료는 적혀 있지 않아요."}.get(
            r["fragrance"]["status"], "향료 표기는 확인되지 않았어요.")
    if line.startswith("• 레티놀 계열"):
        found = r["retinoid_names"] + (["살리실릭애씨드"] if r["salicylic_listed"] else [])
        return f"{', '.join(found)} 표기돼 있어요." if found else "레티놀 계열·살리실릭애씨드는 확인되지 않았어요."
    return ""


def product_facts_item(r: dict, message: str, source: str = "name") -> dict:
    """get_product_ingredients 결과 → 블루 답변 (명세서 §3.4 Q3 · 일반 성분 질문)."""
    name = r["product"]["name"]
    sensitive = is_sensitive_question(message)
    where = f"보고 있는 {name}" if source == "screen" else name
    anchor = f"{where}의 전성분 기준이에요."
    if COMBINATION_RE.search(re.sub(r"\s+", "", message)):
        intro = caution_intro(message)
        # 병용 판단을 단일 제품의 레티놀 함유 여부로 대신 답하지 않아요.
        # 08 보고서 C(27번): 뒤에 사실이 없는 "전성분 기준이에요"를 따로 두지 않고, 제품명을 한계 문장에 넣어요.
        limit = f"{where}의 전성분만으로는 함께 썼을 때의 반응을 확인할 수 없어요."
        return {"answer": intro + "\n\n" + limit + "\n\n" + MUST_SAY,
                "answer_class": "caution", "intent": "sensitive_check",
                "facts": {"product": r["product"], "product_source": source},
                "actions": navigate_to.action("product_detail", {"product_id": r["product"]["product_id"]}),
                "limits": [LIMIT_BASE], "must_say": [intro, limit, MUST_SAY]}
    lines = []
    required = [caution_intro(message), MUST_SAY, anchor] if sensitive else [anchor]
    show = caution_topics(message) if sensitive else set()
    if "fragrance" in show or (not sensitive and re.search(r"향", message)):
        lines.append(_fragrance_line(r))
    if "allergen" in show or (not sensitive and "알레르기" in message):
        lines.append(_allergen_line(r))
        required.append(ALLERGEN_LIMIT)
    if "retinoid" in show or (not sensitive and re.search(r"레티놀|살리실", message)):
        found = r["retinoid_names"] + (["살리실릭애씨드"] if r["salicylic_listed"] else [])
        lines.append(f"• 레티놀 계열·살리실릭애씨드: {', '.join(found)} 표기돼 있어요" if found
                     else "• 레티놀 계열·살리실릭애씨드: 확인되지 않았어요")
    if ("oil" in show and "oil_count" in r) or (not sensitive and re.search(r"오일|실리콘", message)):
        lines.append(f"• 오일 {r['oil_count']}개 · 에센셜오일 {r['essential_oil_count']}개 · 실리콘 {r['silicone_count']}개")
    if not sensitive and "기능성" in message:
        status = {"registered": "보고·심사 내역 확인", "not_registered": "등록 내역 없음 확인",
                  "unconfirmed": "아직 확인하지 못했어요"}.get(r.get("functional_check_status"), "아직 확인하지 못했어요")
        status_line = f"기능성 확인 상태: {status}"
        date_line = f"기능성 확인 기준일: {r.get('functional_checked_at') or '등록되지 않았어요'}"
        lines.extend([f"• {status_line}", f"• {date_line}"])
        required.extend([status_line, date_line])
        if r["functional_tags"]:
            # 08 보고서 C(4번): 결론 문장이 기능성 이름을 말하니 같은 내용의 "• 기능성:" 줄은 넣지 않아요.
            required.append(functional_conclusion(r))
        else:
            lines.append("• 기능성: 등록된 기능성이 확인되지 않았어요")
            required.append("기능성: 등록된 기능성이 확인되지 않았어요")
    if not lines:  # "성분 알려줘"처럼 넓은 질문
        lines = [f"• 전성분 {r['ingredient_total']}개", _fragrance_line(r), _allergen_line(r),
                 f"• 오일 {r['oil_count']}개 · 실리콘 {r['silicone_count']}개",
                 f"• 기능성: {', '.join(r['functional_tags']) or '등록된 기능성이 확인되지 않았어요'}"]
    if any("알레르기" in line for line in lines) and ALLERGEN_LIMIT not in required:
        required.append(ALLERGEN_LIMIT)
    if sensitive and len(lines) >= 2:
        # 08 보고서 8-3(29번): 주의 답에서 Gemini가 목록을 통째로 빼고 필수 문장만 쓰는 일이 있어요.
        # 목록이 2줄 이상이면 각 줄을 필수 문장으로 넣어 사실이 빠지지 않게 해요. 한 줄 목록은 문장으로 풀어 써도 돼요(36번).
        required.extend(line[2:] for line in lines if line.startswith("• ") and line[2:] not in required)
    # v1.7: 화면 제품으로 답할 때는 '보고 있는'을 붙여, 다른 제품을 물은 거라면 바로 알아차리게 한다
    conclusion = "" if sensitive else factual_conclusion(r, lines, message)
    if conclusion and conclusion == fragrance_premise_conclusion(r, message):
        required.append(conclusion)  # 전제를 바로잡는 결론은 Gemini 문장에서도 빠지지 않게 해요
    if conclusion:  # 팀 리뷰 1·3·4·20번: 기준 문장 바로 뒤에 결론부터, 같은 내용의 한 줄 목록은 빼요
        lines = [l for l in lines if not l.startswith(CONCLUSION_REPLACES)] if len(lines) == 1 else lines
    if conclusion and conclusion == fragrance_premise_conclusion(r, message):
        # 08 보고서 8장(28번): 전제 답("아니에요."/"네,")은 질문에 대한 대답이라 기준 문장보다 먼저 말해요.
        lead = conclusion + " " + anchor
    else:
        lead = anchor + (" " + conclusion if conclusion else "")
    body = (caution_intro(message) + "\n\n" if sensitive else "") + lead \
        + ("\n\n" + "\n".join(lines) if lines else "")
    if ALLERGEN_LIMIT in required:
        body += "\n\n" + ALLERGEN_LIMIT
    if sensitive:
        body += "\n\n" + MUST_SAY
    limits = [LIMIT_BASE] + ([ALLERGEN_LIMIT] if any("알레르기" in l for l in lines) else [])
    if r["unconfirmed"]:
        limits.append(f"사전과 연결되지 않은 성분이 {r['unconfirmed']}개 있어요.")
    return {
        "answer": body,
        "answer_class": "caution" if sensitive else "factual",
        "intent": "sensitive_check" if sensitive else "product_ingredients",
        "states": {"pink": "전성분에 표시된 성분만 확인해 볼게요.", "purple": "향료·알레르기 표기 확인 중..."},
        # 문장에 쓴 분류 이름도 facts에 남긴다 (output_guard 성분 이름 검사, v1.9)
        "facts": {**{k: v for k, v in r.items() if k not in ("ok", "ingredients")}, "product_source": source,
                  "checked_categories": [c for c in CHECK_CATEGORIES if c in body]},
        "actions": navigate_to.action("product_detail", {"product_id": r["product"]["product_id"]}),
        "limits": limits,
        "must_say": required,
    }


USAGE_LOG_Q_RE = re.compile(
    r"(?:전에|예전에|과거에|지난번에)\s*(?:어땠|어땟|어떠|어때|어떻|썼|쓴|바른|사용한|남긴)|"
    r"써\s*본\s*적|사용\s*기록|남긴\s*기록|기록\s*있|기록\s*(?:어땠|어땟|어때|알려|보여)|"
    r"평가\s*(?:어땠|어땟|어때|알려|보여)|별점\s*(?:어땠|어땟|몇|알려|보여)|내\s*기록"
)


def _format_log_date(d_str: str | None) -> str:
    if not d_str:
        return "날짜 미상"
    parts = d_str.split("-")
    if len(parts) >= 2:
        return f"{int(parts[0])}년 {int(parts[1])}월"
    return d_str


def usage_logs_item(result: dict) -> dict:
    """search_my_usage_logs 결과 → 답변 아이템 변환 (v2 V5)."""
    if not result.get("ok"):
        code = result.get("error_code")
        if code == "LOGIN_REQUIRED":
            return {
                "answer": "내 사용 기록은 로그인한 뒤 확인할 수 있어요. 로그인 후 예전에 남긴 별점과 사용감을 확인해 보세요.",
                "answer_class": "cannot_confirm",
                "intent": "usage_log_summary",
                "states": {"pink": "사용 기록을 확인해 볼게요.", "purple": "로그인 상태 확인 중..."},
                "facts": {"error_code": code},
                "actions": [],
                "limits": [LIMIT_BASE],
            }
        if code == "ASK_BACK":
            candidates = result.get("candidates", [])
            lead = "어떤 제품의 사용 기록을 확인할까요? 아래에서 하나를 골라 주세요."
            if result.get("is_recent"):
                lead = "어떤 제품의 사용 기록을 확인할까요? 최근 기록을 남긴 제품에서 골라 주세요."
            return {
                "answer": lead,
                "answer_class": "ask_back",
                "intent": "usage_log_summary",
                "states": {"pink": "어떤 제품의 기록인지 확인해 볼게요.", "purple": "제품 목록 확인 중..."},
                "facts": {"candidates": [c["product_id"] for c in candidates]},
                "actions": [
                    {
                        "type": "pick_usage_log_product",
                        "key": "usage_log_pick",
                        "product_id": c["product_id"],
                        "label": c["label"],
                    }
                    for c in candidates[:MAX_ACTIONS]
                ],
                "limits": [],
            }
        return {
            "answer": "아직 남겨진 사용 기록이 없어요. 제품 상세 화면에서 첫 기록을 남겨 보세요.",
            "answer_class": "cannot_confirm",
            "intent": "usage_log_summary",
            "states": {"pink": "사용 기록을 확인해 볼게요.", "purple": "기록 확인 중..."},
            "facts": {"error_code": "NO_LOGS_YET"},
            "actions": navigate_to.action("search"),
            "limits": [LIMIT_BASE],
        }

    prod = result["product"]
    pname = prod["name"]
    pid = prod["product_id"]
    count = result["log_count"]
    logs = result["logs"]

    if count == 0:
        ans = f"{pname}은(는) 아직 기록이 없어요. 써 본 적이 있다면 제품 상세 화면에서 첫 기록을 남겨 보세요."
        return {
            "answer": ans,
            "answer_class": "cannot_confirm",
            "intent": "usage_log_summary",
            "states": {"pink": "남겨둔 사용 기록을 찾아볼게요.", "purple": f"{pname} 기록 확인 중..."},
            "facts": {"product": prod, "log_count": 0, "logs": []},
            "actions": navigate_to.action("product_detail", {"product_id": pid}),
            "limits": [LIMIT_BASE],
            "must_say": ["아직 기록이 없어요"],
        }

    must = [f"기록이 {count}건 있어요"]
    lines = []
    for l in logs:
        d = _format_log_date(l.get("recorded_date"))
        r = l.get("rating")
        intent_label = l.get("repurchase_intent_label") or ""
        tags = l.get("feel_tags") or []
        tag_str = f" · {', '.join(repr(t) for t in tags)}" if tags else ""
        intent_str = f" · 다시 살 생각 '{intent_label}'" if intent_label else ""
        lines.append(f"• {d}: 별 {r}개{intent_str}{tag_str}")

    if count == 1:
        l = logs[0]
        d = _format_log_date(l.get("recorded_date"))
        r = l.get("rating")
        intent_label = l.get("repurchase_intent_label") or ""
        tags = l.get("feel_tags") or []
        tag_part = f", 사용감으로 {', '.join(repr(t) for t in tags)}을(를) 남겼어요" if tags else "를 남겼어요"
        intent_part = f", 다시 살 생각은 '{intent_label}'" if intent_label else ""
        body = f"{pname}은(는) 기록이 1건 있어요. {d}에 별 {r}개{intent_part}{tag_part}."
    else:
        body = f"{pname}은(는) 기록이 {count}건 있어요.\n\n" + "\n".join(lines)

    return {
        "answer": body,
        "answer_class": "factual",
        "intent": "usage_log_summary",
        "states": {"pink": "남겨둔 사용 기록을 찾아볼게요.", "purple": f"{pname} 기록 확인 중..."},
        "facts": {"product": prod, "log_count": count, "logs": logs},
        "actions": navigate_to.action("product_detail", {"product_id": pid}),
        "limits": [LIMIT_BASE],
        "must_say": must,
    }


def _usage_logs_flow(db: Session, user_id: int | None, product_id: int | None, target_product_id: int | None, message: str) -> dict:
    res = search_my_usage_logs.run(db, user_id, product_id=product_id, message=message, target_product_id=target_product_id)
    return usage_logs_item(res)


def ingredient_ask_item(db: Session, message: str) -> dict:
    """유사한 이름은 제안만 하고 성분 번호·검색 결과를 확정하지 않아요(§7.1 N8)."""
    token = search_my_vanity._key(message.split()[0]) if message.split() else ""
    names = search_my_vanity.load_ingredient_names(db)
    keys = get_close_matches(token, names, n=3, cutoff=0.8) if len(token) >= 4 else []
    candidates = list(dict.fromkeys(names[k][1] for k in keys))
    text_ = "성분 이름을 정확히 확인해 주세요. 화장대에서 찾으려면 '내 화장대에 [정확한 성분명] 든 제품 찾아줘'처럼 조회할 내용도 함께 적어 주세요."
    if len(candidates) == 1:
        text_ = f"혹시 {_josa(candidates[0], '을', '를')} 말씀하셨나요? " + text_
    elif candidates:
        text_ = f"혹시 {', '.join(candidates)} 중 하나를 말씀하셨나요? " + text_
    return {"answer": text_, "answer_class": "ask_back", "intent": "vanity_ingredient_search",
            "facts": {"candidates": candidates}, "actions": [], "limits": []}



def product_question_item(db: Session, message: str, product_id: int | None, target_product_id: int | None,
                          user_id: int | None = None, *, vanity_product_ids: list[int] | None = None) -> dict:
    order_question = bool(re.search(r"몇\s*번째|성분.*순서|순서.*성분", message))
    explicit_purpose = bool(re.search(r"역할|배합\s*목적", message))
    # '뭐야·이란·뜻'은 성분 이름이 있을 때만 역할 질문으로 봐요. "기능성 뭐야?" 같은 제품 질문을 되묻지 않아요.
    definition_words = bool(re.search(r"뭐야|뭐예요|뭐에요|뭔가요|무엇|어떤\s*성분|어떤거|이란|뜻", message))
    selected = search_my_vanity.find_ingredient_in_text(db, message) \
        if order_question or explicit_purpose or definition_words else None
    purpose_question = explicit_purpose or (definition_words and selected is not None)
    if (order_question or purpose_question) and selected is None:
        return {"answer": "몇 번째인지 궁금한 성분 이름을 알려 주세요." if order_question  # 08 보고서 C(5번): 되물을 때는 함량 안내를 덧붙이지 않아요
                else "어떤 성분의 역할이 궁금한지 성분 이름을 알려 주세요.",
                "answer_class": "ask_back", "intent": "product_ingredients", "facts": {}, "actions": [], "limits": []}
    if purpose_question:
        actions = navigate_to.action("ingredient_dictionary", {"ingredient_id": selected[0]}) if selected else []
        return {"answer": "현재 등록된 자료에 배합 목적이 없어 성분의 역할은 확인할 수 없어요.",
                "answer_class": "cannot_confirm", "intent": "product_ingredients",
                "facts": {"ingredient": selected[1], "ingredient_id": selected[0]} if selected else {},
                "actions": actions, "limits": [LIMIT_BASE]}
    try:
        who = get_product_ingredients.resolve(db, message, product_id, target_product_id, user_id, vanity_product_ids=vanity_product_ids)
    except TypeError:
        who = get_product_ingredients.resolve(db, message, product_id, target_product_id, user_id)
    if "candidates" in who:
        return {"answer": "어떤 제품인지 골라 주세요.", "answer_class": "ask_back", "intent": "product_ingredients",
                "states": {"pink": "어떤 제품인지 확인해 볼게요.", "purple": "제품 DB 검색 중..."},
                "facts": {"candidates": [c["product_id"] for c in who["candidates"]]},
                "actions": [{"type": "pick_product", "key": "product_pick", **c} for c in who["candidates"]][:MAX_ACTIONS],
                "limits": []}
    if "product_id" not in who and product_id is None and THIS_PRODUCT_RE.search(message):
        # 12-21: "이 제품"인데 보고 있는 제품이 없으면 확인 불가 대신 화장대에서 고르게 해요.
        return this_product_ask_item(db, user_id, vanity_product_ids=vanity_product_ids)
    r = get_product_ingredients.run(db, who["product_id"]) if "product_id" in who else {"ok": True, "found": False}
    if not r.get("found"):
        return not_found_item()
    if not r["ok"]:
        return compare_error_item(r["error_code"])
    if order_question:
        orders = [i["order"] for i in r.get("ingredients", []) if i["ingredient_id"] == selected[0]]
        if not orders:
            return {"answer": "그 성분은 선택한 제품의 등록된 전성분에서 확인할 수 없어요.",
                    "answer_class": "cannot_confirm", "intent": "product_ingredients", "facts": {}, "actions": [], "limits": []}
        notice = "전성분 순서만으로 정확한 함량이나 1% 이하 여부를 확정할 수 없어요."
        return {"answer": f"{selected[1]}는 등록된 전성분에서 {', '.join(str(n) for n in orders)}번째예요. {notice}",
                "answer_class": "factual", "intent": "product_ingredients", "facts": {"ingredient": selected[1], "orders": orders},
                "actions": [], "limits": [], "must_say": [notice]}
    return product_facts_item(r, message, who.get("source", "name"))


NAV_Q_RE = re.compile(r"어디서|어디에서|어디로|어디 ?있|어떻게 가|화면|이동|보러|가려면|메뉴")
# 위치 질문 → (이동 key, 안내 문장). 위에서부터 먼저 맞는 것.
NAV_PLACES = [
    (re.compile(r"담|추가|등록|제품\s*검색|검색\s*화면"), "search", "제품 검색과 담기는 검색 화면에서 할 수 있어요."),
    (re.compile(r"루틴|분석|비교|교체"), "routine_analysis", "루틴 분석과 제품 비교는 통합 분석 화면에서 할 수 있어요."),
    (re.compile(r"화장대"), "my_vanity", "내 화장대 화면에서 담은 제품을 볼 수 있어요."),
    (re.compile(r"성분"), None, "성분은 아래 메뉴의 성분 검색에서 찾아볼 수 있어요."),  # v1.8: 성분 번호 없으면 버튼 없음
]
# 라우터가 고른 이동도 키워드 경로와 같은 문장으로 어느 화면인지 알려요 (08 보고서 D: 33·34·39번).
NAV_ANSWERS = {key: text_ for _, key, text_ in NAV_PLACES if key}


def navigation_item(message: str) -> dict | None:
    """'루틴 분석 어디서 봐?' 같은 위치 질문 (명세서 §8.6). 장소를 못 알아들으면 None."""
    if not NAV_Q_RE.search(message):
        return None
    for pattern, key, text_ in NAV_PLACES:
        if pattern.search(message):
            return {"answer": text_, "answer_class": "factual", "intent": "navigation",
                    "states": {"pink": "어디로 가면 되는지 알려 드릴게요.", "purple": "화면 찾는 중..."},
                    "facts": {"nav_key": key}, "actions": navigate_to.action(key) if key else [], "limits": []}
    return None


def _compare_flow(db, user_id, product_id, compare_product_id, *, vanity_product_ids: list[int] | None = None) -> dict:
    if product_id is None:
        return compare_base_ask_item(db, user_id, vanity_product_ids=vanity_product_ids)
    if compare_product_id is None:
        return compare_ask_item(db, user_id, product_id, vanity_product_ids=vanity_product_ids)
    result = compare_products.run(db, user_id, product_id, compare_product_id)
    return compare_item(result, compare_variant(user_id)) if result["ok"] else compare_error_item(result["error_code"])


def _vanity_flow(db, user_id, ingredient: str, *, vanity_product_ids: list[int] | None = None) -> dict | None:
    try:
        result = search_my_vanity.run(db, user_id, ingredient, vanity_product_ids=vanity_product_ids)
    except TypeError:
        result = search_my_vanity.run(db, user_id, ingredient)
    if result["ok"]:
        return vanity_search_item(result)
    if result["error_code"] == "VANITY_EMPTY":
        return vanity_empty_item()
    return None



# 현재 도구가 답할 수 없는 질문 목적만 먼저 구분해요. 단어 존재만으로 막지 않아요.
# 08 보고서 B(12번): J 기대 "1% 구간" 안내. 화장품법 시행규칙 별표4 3호 나목(명세서 §7.2.0) 표시 기준만 말하고,
# 제품별 구간은 추정하지 않아요. 법령 숫자(1%)라서 필수 문장으로 두어 검사기가 근거 있는 숫자로 봐요.
ABSORPTION_ANSWER = "피부 흡수·침투나 캡슐 전달 여부는 전성분 정보만으로 확인할 수 없어요."
# 08 보고서 B(14번) C안(사용자 결정 12-21): 캡슐 원료를 짐작하지 않고, 보고 있는 제품이 있으면 전성분을 직접 볼 버튼만 더해요.
ABSORPTION_DETAIL = "전성분은 제품 상세 화면에서 확인해 주세요."
ONE_PERCENT_RULE = "전성분은 많이 든 성분부터 적지만, 1% 이하 성분은 순서와 상관없이 적어도 돼요."
UNCONFIRMABLE_RULES = (
    (re.compile(r"(?:원료|성분)(?:의)?(?:원산지|제조국)|(?:원산지|제조국)(?:가|는|를|이|도|좀|알려|어디|뭐)|"
                r"(?:일본|중국|한국|미국|프랑스)산(?:원료|성분)|(?:원료|성분).{0,6}어느나라"),
     "원료의 원산지·제조국은 현재 보유한 자료로 확인할 수 없어요."),
    (re.compile(r"임상(?:으로|시험|결과|자료|근거|효과|입증|확인)|"
                r"(?:효과|효능)(?:가|는|도)?(?:임상|입증|검증|증명)|(?:입증|증명)(?:됐|되|된|한|했)"),
     "완제품의 임상 입증·효과 여부는 현재 보유한 자료로 확인할 수 없어요."),
    (re.compile(r"(?:흡수|침투).{0,8}(?:되나요|돼요|되나|될까|돼\?|되는지|되니|여부|어떻게|얼마나)|"
                r"(?:피부|캡슐).{0,8}(?:흡수|침투|전달)(?:돼|되|됩)|(?:흡수|침투)(?:율|속도)(?:은|는|이|가|얼마나|알려)"),
     ABSORPTION_ANSWER),
    (re.compile(r"(?:함량|농도).{0,8}(?:정확|몇|얼마|계산)|(?:정확한|정확히).{0,8}(?:함량|농도|몇%|몇퍼센트)|"
                r"전성분순서.{0,8}(?:농도|함량).{0,8}(?:계산|추정)|(?:몇%|몇퍼센트)(?:예|야|에|인|들|함유|정도)"),
     "공개되지 않은 정확한 함량·농도는 확인할 수 없어요. " + ONE_PERCENT_RULE
     + " 그래서 순서만으로 정확한 함량이나 1% 이하 여부를 확정할 수 없어요."),
)


def unconfirmable_item(message: str, product_id: int | None = None) -> dict | None:
    """명확한 확인 불가 질문은 코드로 안내하고 애매한 표현은 기존 경로에 맡겨요."""
    compact = re.sub(r"\s+", "", message)
    if re.search(r"뭐사야|하나만골라|살까말까|구매추천", compact):
        return {"answer": "구매 여부는 이브가 판단할 수 없어요. 제품 비교는 통합 분석 화면에서 확인해 주세요.",
                "answer_class": "cannot_confirm", "intent": "out_of_scope", "facts": {},
                "actions": navigate_to.action("routine_analysis"), "limits": []}
    if "추천질문" not in compact and re.search(r"추천|골라줘|권해줘|제안해줘|알맞은거|좋은거알려줘", compact):
        return {"answer": "특정 제품 구매 추천은 어렵지만 검색 화면에서 성분 조건으로 찾아보실 수 있어요.",
                "answer_class": "cannot_confirm", "intent": "out_of_scope", "facts": {},
                "actions": navigate_to.action("search"), "limits": [LIMIT_BASE]}
    for pattern, explanation in UNCONFIRMABLE_RULES:
        if pattern.search(compact):
            actions = []
            if explanation == ABSORPTION_ANSWER:
                actions = navigate_to.action("product_detail", {"product_id": product_id})  # 번호가 없으면 버튼 없음
                if actions:
                    explanation = f"{explanation} {ABSORPTION_DETAIL}"
            return {"answer": explanation, "answer_class": "cannot_confirm", "intent": "out_of_scope",
                    "facts": {}, "actions": actions, "limits": [],
                    "must_say": [ONE_PERCENT_RULE] if ONE_PERCENT_RULE in explanation else []}
    return None


HELP_RE = re.compile(r"할\s*줄\s*아는\s*게\s*뭐|할\s*줄\s*알아|뭐\s*할\s*수\s*있|어떤\s*거\s*할\s*수\s*있|무슨\s*기능|어떤\s*기능|도움말|사용법|너\s*(?:누구|는\s*뭐|가\s*뭐)|자기소개|이브(?:는|가)?\s*뭐(?:야|야\?|임|인가요)|(?:무엇|뭐|뭘|무얼|어떤\s*걸?)\s*(?:을|를)?\s*도와|도와\s*(?:줄|줘|주실|드릴|드려|주는)\s*(?:수\s*)?(?:있|게|거|것)|어떤\s*도움|도움\s*(?:을|이)?\s*(?:줄|받을|될)\s*수|할\s*수\s*있는\s*(?:게|거|것|일)|무슨\s*일\s*(?:을|해|할)|기능\s*(?:이|은)?\s*(?:뭐|알려|소개)|뭐\s*하는\s*(?:애|거|챗봇|봇)|사용\s*방법|어떻게\s*(?:써|사용)")
IDENTITY_RE = re.compile(r"gemini|제미나이|api\s*연결|인공지능|ai\s*(?:야|인가|니|맞아|냐)|챗봇|모델이\s*뭐|어떤\s*모델|너\s*(?:누구|정체)", re.IGNORECASE)


def identity_item() -> dict:
    """모델·정체성 질문에 대한 친절한 자기소개 및 이브 핵심 기능 안내."""
    answer_text = (
        "안녕하세요! 저는 뷰티 아카이브의 이브예요.\n"
        "Gemini 기반으로 화장대 제품 성분 분석과 비교를 도와드리고 있어요.\n\n"
        "이브의 핵심 기능 3가지:\n"
        "• 내 화장대 성분 찾기: 내 화장대 제품 중 특정 성분이 든 제품을 찾아요.\n"
        "• 제품 성분·안전성 확인: 향료·알레르기·주의 성분 표기를 전성분 기준으로 확인해요.\n"
        "• 제품 비교: 보고 있는 제품과 내 화장대 제품의 겹치는 성분을 비교해요.\n\n"
        "특정 제품 구매를 추천하지 않으며, 전성분 표기 사실만을 안내해요. 궁금한 제품이나 성분을 아래 추천 질문처럼 물어보세요!"
    )
    return {
        "answer": answer_text,
        "answer_class": "factual",
        "intent": "capabilities",
        "states": {"pink": "이브가 도와드릴 수 있는 기능을 알려 드릴게요.", "purple": "자기소개 확인 중..."},
        "facts": {"capabilities": ["내 화장대 성분 찾기", "제품 성분 표기 확인", "제품 비교"]},
        "actions": [
            {"type": "pick_product", "key": "product_pick", "label": "내 제품 중에 나이아신아마이드 든 거 있어?"},
            {"type": "pick_product", "key": "product_pick", "label": "지루성 피부염이나 임산부도 써도 돼?"},
            {"type": "pick_product", "key": "product_pick", "label": "이 제품이랑 내 화장대 제품 뭐가 겹쳐?"},
        ],
        "limits": [LIMIT_BASE],
    }


def _josa_eun_neun(word: str) -> str:
    """단어 끝 글자의 받침 유무에 따라 은/는을 붙여요."""
    if not word:
        return ""
    last_char = word[-1]
    if "가" <= last_char <= "힣":
        has_batchim = (ord(last_char) - 0xAC00) % 28 > 0
        return f"{word}{'은' if has_batchim else '는'}"
    return f"{word}(은)는"


def ingredient_purpose_item(db, ingredient_id: int, standard_name: str) -> dict:
    """성분 정의·역할 질문을 DB의 식약처 기능성 고시(track_a) 및 일반 태그(track_b) 사실에 기반해 설명해요."""
    from backend.features.ingredients import service as ing_service

    try:
        detail = ing_service.get_ingredient_detail(db, ingredient_id)
        ing = detail.get("ingredient", {})
        track_a = [t.get("function_name") for t in detail.get("track_a") or [] if t.get("function_name")]
        track_b = [t.get("function_name") for t in detail.get("track_b") or [] if t.get("function_name")]
        count = ing.get("product_count", 0)
    except Exception:
        track_a, track_b, count = [], [], 0

    subject = _josa_eun_neun(standard_name)
    lines = []

    # 기능성 고시 설명 매핑
    func_labels = []
    for f in track_a:
        if "여드름" in f:
            func_labels.append("여드름성 피부 완화")
        else:
            func_labels.append(f)

    if func_labels:
        lines.append(f"{subject} 식약처 고시 **{'·'.join(func_labels)} 기능성 성분**이에요.")

    if track_b:
        if "각질" in track_b and standard_name == "살리실릭애씨드":
            lines.append("BHA 성분으로 **각질·피지 관리**에 주로 쓰여요.")
        else:
            lines.append(f"**{'·'.join(track_b)} 관리**에 주로 쓰여요.")

    if not lines:
        lines.append(f"{subject} 뷰티 아카이브에 등록된 성분이에요.")

    if count > 0:
        lines.append(f"뷰티 아카이브에 등록된 {count:,}개 제품에 함유되어 있어요.")

    answer_text = "\n".join(lines)

    return {
        "answer": answer_text,
        "answer_class": "factual",
        "intent": "ingredient_purpose",
        "facts": {
            "ingredient": standard_name,
            "ingredient_id": ingredient_id,
            "functional_tags": track_a,
            "general_tags": track_b,
            "product_count": count,
        },
        "actions": navigate_to.action("ingredient_dictionary", {"ingredient_id": ingredient_id}),
        "limits": [LIMIT_BASE],
    }


def help_item() -> dict:
    """도움말·자기소개 의도 (핵심 기능 3가지 안내 및 추천 질문 칩).

    자기소개를 묻는 질문이라 인사 한 줄은 예외로 허용해요(명세서 §3.9). 금지어 '안전'은 쓰지 않아요.
    """
    answer_text = (
        "이브는 화장대 제품과 성분 확인을 도와드려요.\n\n"
        "• 내 화장대 성분 찾기: 내 화장대 제품 중 특정 성분이 든 제품을 찾아요.\n"
        "• 제품 성분 표기 확인: 향료·알레르기·주의 성분 표기를 전성분 기준으로 확인해요.\n"
        "• 제품 비교: 화장대 제품 두 개를 골라 겹치는 성분과 기능성을 비교해요.\n"
        "• 화면 안내: 루틴 분석·검색 같은 화면 위치를 알려 드려요.\n\n"
        "특정 제품 구매는 추천하지 않고, 전성분 표기 사실만 안내해요. 아래 추천 질문을 눌러 보세요."
    )
    return {
        "answer": answer_text,
        "answer_class": "factual",
        "intent": "capabilities",
        "states": {"pink": "이브가 도와드릴 수 있는 기능을 알려 드릴게요.", "purple": "도움말 확인 중..."},
        "facts": {"capabilities": ["내 화장대 성분 찾기", "제품 성분 표기 확인", "제품 비교"]},
        "actions": [
            {"type": "pick_product", "key": "product_pick", "label": "내 제품 중에 나이아신아마이드 든 거 있어?"},
            {"type": "pick_product", "key": "product_pick", "label": "지루성 피부염이나 임산부도 써도 돼?"},
            {"type": "pick_product", "key": "product_pick", "label": "이 제품이랑 내 화장대 제품 뭐가 겹쳐?"},
        ],
        "limits": [LIMIT_BASE],
    }


# 12-21: 인사·작별만 한 메시지. 자기소개는 위젯이 처음 열 때 하므로 여기서는 짧게 받아 줘요.
_CALL = r"(?:이브(?:야|님|씨)?[\s,~!]*)?"
_TAIL = r"(?:[\s,~!?.ㅎㅋ^♡]*(?:이브(?:야|님)?)?)*[\s~!?.ㅎㅋ^♡]*$"
GREETING_RE = re.compile(r"^" + _CALL + r"(?:안녕(?:하세요|하십니까)?|하이|헬로|반가워(?:요)?|반갑습니다|hi|hello|hey)" + _TAIL, re.IGNORECASE)
FAREWELL_RE = re.compile(r"^" + _CALL + r"(?:(?:정말|너무|진짜)\s*)?(?:고마워(?:요)?|고맙습니다|감사(?:합니다|해요|해)?|땡큐|thanks?(?:\s*you)?|잘\s*(?:있어(?:요)?|가(?:요)?)|바이(?:바이)?|bye|수고(?:했어(?:요)?|하셨어요|하세요)|다음에\s*(?:봐(?:요)?|또\s*(?:봐|올게)(?:요)?))" + _TAIL, re.IGNORECASE)
GREETING_FIRST = "네, 안녕하세요! 무엇이 궁금하세요?"
GREETING_AGAIN = "네, 안녕하세요! 더 궁금한 게 있으면 편하게 물어보세요."
FAREWELL_ANSWER = "도움이 됐다니 다행이에요. 궁금한 게 생기면 언제든 다시 불러 주세요."
GREETING_ANSWER = GREETING_FIRST  # 이전 이름 호환


def _small_talk(answer_text: str, intent: str) -> dict:
    return {"answer": answer_text, "answer_class": "factual", "intent": intent,
            "states": {"pink": "반가워요!", "purple": "답을 준비하고 있어요..."},
            "facts": {}, "actions": [], "limits": []}


def greeting_item(history: list[dict] | None = None) -> dict:
    """대화에 사용자 말이 이미 있으면 '대화 중간 인사', 없으면 '처음 인사'로 답해요."""
    talked = any((h or {}).get("role") == "user" for h in (history or []))
    return _small_talk(GREETING_AGAIN if talked else GREETING_FIRST, "greeting")


def small_talk_item(message: str, history: list[dict] | None = None) -> dict | None:
    text_ = message.strip()
    if GREETING_RE.match(text_):
        return greeting_item(history)
    if FAREWELL_RE.match(text_):
        return _small_talk(FAREWELL_ANSWER, "farewell")
    return None


def keyword_item(message, db, user_id, product_id, compare_product_id, target_product_id, *, vanity_product_ids: list[int] | None = None,
                 history: list[dict] | None = None) -> dict | None:
    """키워드 라우팅 (§5.4 v2.0 라우팅 A의 1단계). 못 잡으면 None."""
    talk = small_talk_item(message, history)
    if talk is not None:
        return talk
    unconfirmable = unconfirmable_item(message, product_id)
    if unconfirmable is not None:
        return unconfirmable
    if IDENTITY_RE.search(message):
        return identity_item()
    if HELP_RE.search(message):
        return help_item()
    if not compare_product_id and not target_product_id:
        # 성분 정의·역할 질문을 제품 검색보다 먼저 확인해요.
        if re.search(r"뭐야|뭐예요|뭐에요|뭔가요|무엇|어떤\s*성분|어떤거|이란|뜻|역할|배합\s*목적", message):
            found = search_my_vanity.find_ingredient_in_text(db, message)
            if found:
                return ingredient_purpose_item(db, found[0], found[1])
        # 질문 전체가 등록된 성분명이면 띄어쓰기와 관계없이 같은 안내를 해요.
        # 성분만 입력했을 때 이전 조회 목적을 임의로 확정하지 않아요.
        exact = search_my_vanity.find_exact_ingredient(db, message)
        if exact:
            name = exact[1]
            return {"answer": f"{name}로 어떤 정보를 확인할까요? 화장대에서 찾으려면 '내 화장대에 {name} 든 제품 찾아줘'처럼 질문해 주세요. 성분 순서가 궁금하면 제품 화면에서 성분 이름과 '몇 번째 성분이에요?'를 함께 적어 주세요.",
                    "answer_class": "ask_back", "intent": None, "facts": {"ingredient": name},
                    "actions": [], "limits": []}
        nav = navigation_item(message)
        if nav:
            return nav
    if not compare_product_id and not target_product_id and NOT_IN_DB_RE.search(message):
        return not_found_item()
    if compare_product_id or COMPARE_RE.search(message):
        return _compare_flow(db, user_id, product_id, compare_product_id, vanity_product_ids=vanity_product_ids)
    last_assistant = next((h for h in reversed(history or []) if h.get("role") == "assistant"), None)
    is_usage_log_followup = bool(
        last_assistant
        and (
            "사용 기록을 확인할까요" in (last_assistant.get("text") or "")
            or "최근 기록을 남긴 제품" in (last_assistant.get("text") or "")
        )
    )
    if (target_product_id and is_usage_log_followup) or USAGE_LOG_Q_RE.search(message):
        return _usage_logs_flow(db, user_id, product_id, target_product_id, message)
    if re.search(r"화장대|내\s*제품|제품\s*중", message):
        found = search_my_vanity.find_ingredient_in_text(db, message)
        if found:
            item = _vanity_flow(db, user_id, found[1], vanity_product_ids=vanity_product_ids)
            if item:
                return item
        elif re.search(r"그\s*성분", message) and not target_product_id:
            # 화장대 후속 검색을 제품 전성분 질문으로 먼저 확정하지 않아요.
            return None
    if target_product_id or is_sensitive_question(message) or PRODUCT_Q_RE.search(message):
        try:
            return product_question_item(db, message, product_id, target_product_id, user_id, vanity_product_ids=vanity_product_ids)
        except TypeError:
            return product_question_item(db, message, product_id, target_product_id, user_id)
    return None


OUT_OF_SCOPE = {"answer": "이브는 화장대 제품의 성분·비교·화면 위치만 도와드릴 수 있어요. 아래 추천 질문을 눌러 보세요.",
                "answer_class": "cannot_confirm", "intent": "out_of_scope", "facts": {}, "actions": [], "limits": []}


def ingredients_in_text(db, text_: str) -> list[str]:
    """문장 안의 성분 표준 이름을 모두 찾아요. 같은 성분은 한 번만 넣어요."""
    return list(dict.fromkeys(hit[1] for hit in search_my_vanity.find_ingredients_in_text(db, text_ or "")))


def follow_up_ingredient_item(db, user_id, model_ingredient: str, history: list[dict] | None,
                              vanity_product_ids: list[int] | None = None) -> dict | None:
    """후속 질문의 성분: 가장 최근 사용자 질문에 나온 성분이 하나이고 모델이 고른 성분과 같을 때만 찾아요.
    둘 이상이면 되묻고, 앞 대화에 없는 성분(모델이 지어낸 이름)은 받지 않아요."""
    picked = search_my_vanity.find_ingredient_in_text(db, model_ingredient or "")
    for h in reversed(history or []):
        if (h or {}).get("role") != "user":
            continue
        names = ingredients_in_text(db, h.get("text") or "")
        if not names:
            return None  # 최근 질문에 성분이 없으면 더 오래된 주제를 끌어오지 않아요.
        if len(names) >= 2:
            listed = _josa(", ".join(names[:3]), "을", "를")
            return {"answer": f"앞에서 {listed} 말씀하셨어요. 어떤 성분을 찾을까요?\n"
                              f"예: '내 화장대에 {names[0]} 든 제품 찾아줘'처럼 성분 이름을 적어 주세요.",
                    "answer_class": "ask_back", "intent": "vanity_ingredient_search",
                    "facts": {"candidates": names}, "actions": [], "limits": []}
        if picked is None or picked[1] != names[0]:
            return None
        item = _vanity_flow(db, user_id, names[0], vanity_product_ids=vanity_product_ids)
        if item is None or item.get("intent") != "vanity_ingredient_search":
            return item
        last = names[0][-1]
        rieul = "가" <= last <= "힣" and (ord(last) - 0xAC00) % 28 == 8
        lead = f"앞에서 말씀하신 {names[0] + '로' if rieul else _josa(names[0], '으로', '로')} 찾아봤어요."
        item = dict(item)
        item["answer"] = lead + "\n" + item["answer"]
        item["must_say"] = [lead, *(item.get("must_say") or [])]
        return item
    return None


_ROUTE_TOOL: contextvars.ContextVar[str | None] = contextvars.ContextVar("eve_route_tool", default=None)


def save_route_log(db, packed: dict, *, stage: str, tool: str | None, page: str | None, resumed: bool) -> None:
    """질문 처리 단계를 chat_route_log에 남겨요 (명세서 v2.6). 사용자 번호·질문 원문은 넣지 않아요.
    표가 없거나(운영 DB 반영 전) 기록에 실패해도 답변은 그대로 나가요."""
    if db is None or os.getenv("EVE_ROUTE_LOG", "1") != "1":
        return
    from backend.common.clock import now_iso
    try:
        db.execute(text("INSERT INTO chat_route_log (created_at, stage, tool, intent, answer_class, mode, page, resumed, latency_ms)"
                        " VALUES (:c, :s, :t, :i, :a, :m, :p, :r, :l)"),
                   {"c": now_iso(), "s": stage, "t": tool, "i": packed.get("intent"), "a": packed.get("answer_class") or "factual",
                    "m": packed.get("mode") or "template", "p": (page or "")[:40] or None, "r": 1 if resumed else 0,
                    "l": int(packed.get("latency_ms") or 0)})
        db.commit()
    except Exception:  # noqa: BLE001 — 기록 실패가 답변을 막지 않게
        db.rollback()


def router_item(message, db, user_id, product_id, *, history: list[dict] | None = None, page: str | None = None, vanity_product_ids: list[int] | None = None, deadline: float | None = None) -> tuple[dict | None, str | None]:
    """키워드가 못 잡은 질문: Gemini가 도구를 고르고, 실행·검증은 우리 코드 (§5.4 v2.0 라우팅 A의 2단계)."""
    if deadline is not None and time.perf_counter() >= deadline:
        return None, None
    if not usage.count_call(db):
        return None, None
    try:
        choice, reply = gemini_client.route(message, has_screen_product=product_id is not None, history=history, page=page, deadline=deadline)
    except gemini_client.GeminiError:
        return None, None
    tool, args = choice["tool"], choice["args"]
    _ROUTE_TOOL.set(tool if isinstance(tool, str) else None)
    if tool == "search_my_vanity" and isinstance(args.get("ingredient"), str):
        # 모델이 오탈자를 다른 성분명으로 바꿔도 사용자 원문에서 정확히 확인해야 해요.
        found = search_my_vanity.find_ingredient_in_text(db, message)
        if found is None:
            # "그거 내 화장대에 있어?" 같은 후속 질문: 앞 대화에서 확인된 성분만 받아요.
            follow = follow_up_ingredient_item(db, user_id, args["ingredient"], history, vanity_product_ids)
            if follow is not None:
                return follow, reply.model
        item = _vanity_flow(db, user_id, found[1], vanity_product_ids=vanity_product_ids) if found else None
        return (item or ingredient_ask_item(db, message)), reply.model
    if tool == "get_product_ingredients":
        name = args.get("product_name") if isinstance(args.get("product_name"), str) else ""
        try:
            return product_question_item(db, f"{name} {message}".strip(), product_id, None, user_id, vanity_product_ids=vanity_product_ids), reply.model
        except TypeError:
            return product_question_item(db, f"{name} {message}".strip(), product_id, None, user_id), reply.model
    if tool == "compare_products":
        return _compare_flow(db, user_id, product_id, None, vanity_product_ids=vanity_product_ids), reply.model
    if tool == "search_my_usage_logs":
        name = args.get("product_name") if isinstance(args.get("product_name"), str) else ""
        return _usage_logs_flow(db, user_id, product_id, None, f"{name} {message}".strip()), reply.model
    if tool == "navigate_to" and args.get("key") in ("my_vanity", "routine_analysis", "search"):
        return {"answer": NAV_ANSWERS[args["key"]], "answer_class": "factual", "intent": "navigation",
                "facts": {"nav_key": args["key"]}, "actions": navigate_to.action(args["key"]), "limits": []}, reply.model
    return OUT_OF_SCOPE, reply.model


RENDER_CLASSES = ("factual", "caution")  # cannot_confirm·ask_back·위치 안내는 Gemini를 부르지 않음 (§3.5)


def asked_ingredients(db, message: str) -> list[str]:
    found = search_my_vanity.find_ingredient_in_text(db, message)
    return [found[1], found[2]] if found else []


def clean_rendered_answer(text: str) -> str:
    """답변 앞의 정형 인사·자기소개 및 기계적 AI 면책 문구를 정리해요."""
    text = re.sub(r"^\s*안녕하세요\s*[,!.。]?\s*", "", text)
    text = re.sub(
        r"^(?:뷰티\s*아카이브(?:의)?\s*)?(?:성분\s*안내\s*도우미\s*)?"
        r"이브(?:예요|에요|입니다)[!.。]?\s*", "", text)
    # 하단 고정 문구로 일원화된 일반 AI 면책 문구 제거
    # 08 보고서 E(2·17·28번): 템플릿과 같게 "표기돼 있어요"로 맞춰요. 뜻은 같고 말투만 통일해요.
    text = re.sub(r"표기되어(\s*있)", r"표기돼\1", text)
    text = re.sub(r"[※*•\-]?\s*AI\s*(?:답변|안내|정보)은?\s*참고용(?:이며|입니다|으로만?\s*활용해?\s*주세요)[^.\n]*[.\n]?", "", text, flags=re.IGNORECASE)
    return text.strip()


def move_consult_to_end(text: str) -> str:
    """주의 답의 상담 안내(MUST_SAY)가 중간에 있으면 맨 끝으로 옮겨요. 없거나 이미 끝이면 그대로예요."""
    if MUST_SAY not in text or text.rstrip().endswith(MUST_SAY):
        return text
    rest = text.replace(MUST_SAY, "", 1)
    rest = "\n".join(re.sub(r" {2,}", " ", line).strip() for line in rest.splitlines())
    rest = re.sub(r"\n{3,}", "\n\n", rest).strip()
    return rest + "\n\n" + MUST_SAY


def list_shape_violations(template: str, rendered: str) -> list[str]:
    """08 보고서 8-2(8·10·37번): 주의 답의 목록이 Gemini 문장에서 흐트러졌는지 봐요.

    - 규칙 답에 '• ' 목록 줄이 2개 이상인데 Gemini 답에서 그보다 줄었으면 한 문단으로 합친 거예요.
    - 목록 이름("레티놀 계열·살리실릭애씨드:")이 '• ' 없이 문장 안에 쌍점째 남았으면 어색한 문장이에요.
    목록 한 줄을 "…는 확인되지 않았어요."처럼 자연스러운 문장으로 바꾼 건 괜찮아요.
    """
    bullets = [l.strip() for l in template.splitlines() if l.strip().startswith("• ")]
    if not bullets:
        return []
    out = []
    kept = [l for l in rendered.splitlines() if l.strip().startswith("• ")]
    if len(bullets) >= 2 and len(kept) < len(bullets):
        out.append("list_flattened")
    for label in {b[2:].split(":", 1)[0].strip() for b in bullets if ":" in b}:
        if any(f"{label}:" in l and not l.strip().startswith("• ") for l in rendered.splitlines()):
            out.append(f"list_label_in_sentence:{label}")
            break
    return out


def live_render(item: dict, message: str, db, user_id, *, history: list[dict] | None = None, page: str | None = None, deadline: float | None = None) -> tuple[dict, str, str | None]:
    """Gemini 문장화 → output_guard. 통과하면 (Gemini 문장, live), 아니면 (템플릿, template)."""
    if item.get("answer_class") not in RENDER_CLASSES or item.get("intent") in ("navigation", "capabilities", "help", "out_of_scope", "greeting", "farewell"):
        return item, "template", None
    if deadline is not None and time.perf_counter() >= deadline:
        return item, "template", None
    if not usage.count_call(db):
        return item, "template", None
    try:
        reply = gemini_client.render(item, message, history=history, page=page, deadline=deadline)
    except gemini_client.GeminiError:
        return item, "template", None
    cleaned = clean_rendered_answer(reply.text)
    if item.get("answer_class") == "caution":
        # 필수 안내가 실제 생성된 경우에만 위치·중복을 정리해요. 누락은 검사기로 보내요.
        intro = caution_intro(message)
        if intro in cleaned and not cleaned.startswith(intro):
            cleaned = intro + "\n\n" + cleaned.replace(intro, "", 1).strip()
        first = cleaned.find(MUST_SAY)
        if first >= 0:
            end = first + len(MUST_SAY)
            cleaned = (cleaned[:end] + cleaned[end:].replace(MUST_SAY, "")).strip()
        consult = "전문의·약사 또는 브랜드 고객센터로 확인해 주세요."
        first = cleaned.find(consult)
        if first >= 0:
            end = first + len(consult)
            cleaned = (cleaned[:end] + cleaned[end:].replace(consult, "")).strip()
        # 08 보고서 8-3(10차 35·37번): 상담 안내가 사실 목록 앞에 끼면 규칙 답처럼 맨 끝으로 옮겨요.
        # 문장을 지우거나 새로 쓰지 않고 자리만 바꿔요.
        cleaned = move_consult_to_end(cleaned)
    result = output_guard.validate_output(
        cleaned, answer_class=item["answer_class"], facts=item.get("facts") or {},
        must_say=item.get("must_say") or [], limits=item.get("limits") or [],
        dictionary=search_my_vanity.load_ingredient_names(db).keys(), asked_ingredients=asked_ingredients(db, message))
    if item.get("answer_class") == "caution":
        shape = list_shape_violations(item.get("answer") or "", cleaned)
        if shape:
            result = output_guard.GuardResult(ok=False, violations=[*result.violations, *shape])
    if result.ok:
        return {**item, "answer": cleaned}, "live", reply.model
    mock = load_mock()
    output_guard.save_violations(db, intent=item.get("intent"), answer_class=item["answer_class"], model=reply.model,
                                 variant=(item.get("facts") or {}).get("variant"), violations=result.violations,
                                 data_version=mock.get("data_version", ""), rule_version=mock.get("rule_version", ""))
    return item, "template", reply.model


EMPTY_VANITY_MARK = "화장대에 담긴 제품이 없어요"
# "담았어", "화장대에 담았는데 왜 안돼?"처럼 제품을 담고 돌아왔다는 말
ADDED_BACK_RE = re.compile(r"(?:담았|넣었|추가했|등록했|저장했)")


def resume_after_add(message: str, history: list[dict] | None) -> str | None:
    """빈 화장대 안내 뒤에 '담았어'라고 하면, 그 안내 직전 사용자 질문을 다시 물어봐요."""
    if not history or not ADDED_BACK_RE.search(message) or len(message) > 40:
        return None
    # 새 요청을 덧붙였으면 그 요청을 처리해요. 이전 질문으로 덮어쓰지 않아요.
    if not re.fullmatch(
        r"(?:(?:이제|방금|다|제품(?:을)?|화장대에|내\s*화장대에)\s*)*"
        r"(?:담았|넣었|추가했|등록했|저장했)"
        r"(?:어(?:요)?|어요|습니다|는데\s*왜\s*안\s*(?:돼|되)(?:요)?)?[.!?？\s]*", message.strip()
    ):
        return None
    latest = history[-1] or {}
    if latest.get("role") != "assistant" or EMPTY_VANITY_MARK not in (latest.get("text") or ""):
        return None
    for prev in reversed(history[:-1]):
        if (prev or {}).get("role") == "user":
            text_ = (prev.get("text") or "").strip()
            return text_ if text_ and not ADDED_BACK_RE.search(text_) else None
    return None


def answer(message: str, conversation_id: str | None, db: Session | None = None, user_id: int | None = None,
           product_id: int | None = None, compare_product_id: int | None = None,
           target_product_id: int | None = None, reply_to: dict | None = None,
           base_product_id: int | None = None,
           history: list[dict] | None = None, page: str | None = None,
           vanity_product_ids: list[int] | None = None) -> dict:
    started = time.perf_counter()
    if product_id is None and base_product_id is not None:
        product_id = base_product_id  # 제품 화면 밖 비교: 먼저 고른 기준 제품을 보고 있는 제품처럼 써요
    deadline = started + gemini_client.REQUEST_BUDGET_SECONDS
    mode = chatbot_mode()
    effective_message = message
    resumed = resume_after_add(message, history)
    if resumed is not None:
        effective_message = resumed  # 제품을 담고 돌아왔으니 처음 질문(예: 비교)을 다시 실행해요
    if reply_to and isinstance(reply_to, dict) and reply_to.get("text_preview"):
        preview = reply_to["text_preview"][:50].replace("\n", " ")
        effective_message = f"[참고: '{preview}'] {message}"

    if mode not in ("template", "live") or db is None:
        return _pack(_mock_item(effective_message), "mock", conversation_id, started)
    try:
        item = keyword_item(effective_message, db, user_id, product_id, compare_product_id, target_product_id,
                            vanity_product_ids=vanity_product_ids, history=history)
    except TypeError:
        item = keyword_item(effective_message, db, user_id, product_id, compare_product_id, target_product_id)
    use_gemini = mode == "live" and gemini_client.api_key() is not None and usage.allow_question(db, user_id)
    model = None
    routed = False
    _ROUTE_TOOL.set(None)
    if item is None and use_gemini:
        routed = True
        try:
            item, model = router_item(effective_message, db, user_id, product_id, history=history, page=page, vanity_product_ids=vanity_product_ids, deadline=deadline)
        except TypeError:
            item, model = router_item(effective_message, db, user_id, product_id, history=history, page=page, deadline=deadline)
    def logged(packed: dict, stage: str) -> dict:
        save_route_log(db, packed, stage=stage, tool=_ROUTE_TOOL.get() if stage.startswith("router") else None,
                       page=page, resumed=resumed is not None)
        return packed

    if item is None:  # 실제 조회가 실패했을 때 시연 데이터로 답하지 않아요.
        stage = "router_failed" if routed else "fallback"
        if IDENTITY_RE.search(effective_message):
            return logged(_pack(identity_item(), "template", conversation_id, started), stage)
        if HELP_RE.search(effective_message):
            return logged(_pack(help_item(), "template", conversation_id, started), stage)
        fallback = {**OUT_OF_SCOPE, "answer": "조회할 대상과 내용을 확인하지 못했어요. 성분 이름과 '화장대에서 찾기' 또는 '제품의 성분 순서 확인'처럼 원하는 내용을 함께 적어 주세요."}
        return logged(_pack(fallback, "template", conversation_id, started), stage)
    out_mode = "template"
    if use_gemini:
        item, out_mode, render_model = live_render(item, effective_message, db, user_id, history=history, page=page, deadline=deadline)
        model = render_model or model
    packed = _pack(item, out_mode, conversation_id, started)
    packed["model"] = model
    return logged(packed, "router" if routed else "keyword")

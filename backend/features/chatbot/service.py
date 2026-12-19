"""이브 챗봇 처리 (명세서 §5.3).

- mock: 질문 문장을 보고 시연 Mock JSON(Q1~Q4)의 답을 그대로 돌려준다.
- template(·live): 도구가 있는 질문은 DB에서 직접 계산해 템플릿 문장으로 답한다.
  아직 도구가 없는 질문은 mock 답을 쓴다. Gemini 문장화(live)는 다음 단계.
"""

import json
import os
import re
import time
import uuid
from functools import lru_cache

from sqlalchemy.orm import Session

from backend.config import STATIC_DIR
from backend.features.chatbot.llm import gemini_client, usage
from backend.features.chatbot.tools import compare_products, get_product_ingredients, navigate_to, search_my_vanity
from backend.features.chatbot.validators import output_guard

MOCK_PATH = STATIC_DIR / "data" / "eve_demo_mock_v1.json"
VALID_MODES = ("live", "mock", "template", "off")
MAX_ACTIONS = 8  # 되묻기 때 화장대 제품 버튼 최대 개수

ONLY_CHIPS = "지금은 추천 질문으로만 답할 수 있어요. 아래 질문 중 하나를 눌러 주세요."


def chatbot_mode() -> str:
    mode = os.getenv("CHATBOT_MODE", "mock").strip().lower()
    return mode if mode in VALID_MODES else "mock"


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


def compare_ask_item(db: Session, user_id: int | None, product_id: int) -> dict:
    """v1.4 결정: 비교 상대는 항상 되묻는다. 화장대 제품(현재 제품 제외)을 버튼으로 보여 준다."""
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
        "actions": [{"type": "pick_compare", "key": "compare_pick", "product_id": i, "label": names.get(i, str(i))}
                    for i in ids][:MAX_ACTIONS],
        "limits": [],
    }


def compare_item(result: dict, variant: str) -> dict:
    """compare_products 결과 → 블루 답변 (명세서 §3.3 문구 모양, 구매 지시 없음)."""
    pa, pb = result["products"]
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
    head = f"이브가 비교해 봤어요. 두 제품에 같은 성분이 {result['shared_count']}개 있어요."
    if variant == "B":
        head += f" 성분이 적은 쪽 제품 기준으로 {round(result['overlap_rate'] * 100)}%가 겹쳐요."
    body = head + ("\n\n" + "\n".join(lines) if lines else "")
    body += "\n\n겹친다고 좋거나 나쁜 건 아니에요. 성분이 겹쳐도 함량과 제형은 제품마다 달라요."
    return {
        "answer": body,
        "answer_class": "factual",
        "intent": "product_compare",
        "states": {"pink": "두 제품을 나란히 놓고 볼게요.", "purple": "공통 성분·기능성 비교 중..."},
        "facts": {**{k: v for k, v in result.items() if k != "ok"}, "variant": variant},
        "actions": navigate_to.action("compare", {"comparison_id": result.get("comparison_id")}),  # v1.8: 기록 없으면 버튼 없음
        "limits": [LIMIT_BASE, COMPARE_LIMIT],
    }


def compare_error_item(code: str) -> dict:
    text_ = {"PRODUCT_NOT_FOUND": "그 제품은 확인하지 못했어요.",
             "NO_INGREDIENTS": "전성분이 등록되지 않은 제품이 있어서 비교하지 못했어요."}.get(code, "비교할 두 제품을 다시 골라 주세요.")
    return {"answer": text_, "answer_class": "cannot_confirm", "intent": "product_compare",
            "facts": {"error_code": code}, "actions": [], "limits": []}


CHECK_CATEGORIES = ["레티놀 계열", "살리실릭애씨드", "에센셜오일", "오일", "실리콘", "향료"]
SENSITIVE_RE = re.compile(r"임산부|임신|수유|지루|아토피|질환|피부염|안전|부작용")
PRODUCT_Q_RE = re.compile(r"향료|향|알레르기|오일|실리콘|기능성|성분|레티놀|살리실")
MUST_SAY = "질환·임신 중 사용 여부는 전문의·약사 또는 브랜드 고객센터로 확인해 주세요."
ALLERGEN_LIMIT = "알레르기 유발 성분은 씻어내는 제품 0.01% 초과, 씻어내지 않는 제품 0.001% 초과일 때 표시돼요."
NOT_FOUND_ANSWER = "이브가 찾아봤는데, 그 제품은 뷰티 아카이브 DB에서 확인하지 못했어요. 제품명과 브랜드를 다시 확인해 주세요."


def _fragrance_line(r: dict) -> str:
    return {"listed": "• 향료: 표기돼 있어요", "not_listed": "• 향료: 전성분에 적혀 있지 않아요"}.get(
        r["fragrance"]["status"], "• 향료: 확인되지 않았어요")


def _allergen_line(r: dict) -> str:
    a = r["allergens"]
    return f"• 알레르기 유발 성분: {len(a)}개 표기 ({', '.join(x['name'] for x in a)})" if a else \
        "• 알레르기 유발 성분: 전성분에 표기된 것이 확인되지 않았어요"


def product_facts_item(r: dict, message: str, source: str = "name") -> dict:
    """get_product_ingredients 결과 → 블루 답변 (명세서 §3.4 Q3 · 일반 성분 질문)."""
    name = r["product"]["name"]
    sensitive = bool(SENSITIVE_RE.search(message))
    lines = []
    if sensitive or re.search(r"향", message):
        lines.append(_fragrance_line(r))
    if sensitive or "알레르기" in message:
        lines.append(_allergen_line(r))
    if sensitive or re.search(r"레티놀|살리실", message):
        found = r["retinoid_names"] + (["살리실릭애씨드"] if r["salicylic_listed"] else [])
        lines.append(f"• 레티놀 계열·살리실릭애씨드: {', '.join(found)} 표기돼 있어요" if found
                     else "• 레티놀 계열·살리실릭애씨드: 확인되지 않았어요")
    if not sensitive and re.search(r"오일|실리콘", message):
        lines.append(f"• 오일 {r['oil_count']}개 · 에센셜오일 {r['essential_oil_count']}개 · 실리콘 {r['silicone_count']}개")
    if not sensitive and "기능성" in message:
        lines.append(f"• 기능성: {', '.join(r['functional_tags'])}" if r["functional_tags"] else "• 기능성: 등록된 기능성이 확인되지 않았어요")
    if not lines:  # "성분 알려줘"처럼 넓은 질문
        lines = [f"• 전성분 {r['ingredient_total']}개", _fragrance_line(r), _allergen_line(r),
                 f"• 오일 {r['oil_count']}개 · 실리콘 {r['silicone_count']}개",
                 f"• 기능성: {', '.join(r['functional_tags']) or '등록된 기능성이 확인되지 않았어요'}"]
    # v1.7: 화면 제품으로 답할 때는 '보고 있는'을 붙여, 다른 제품을 물은 거라면 바로 알아차리게 한다
    where = f"보고 있는 {name}" if source == "screen" else name
    body = f"이브가 확인해 봤어요. {where}의 전성분 기준이에요.\n\n" + "\n".join(lines)
    if sensitive:
        body += "\n\n이 부분은 이브가 판단할 수 없어요. " + MUST_SAY
    limits = [LIMIT_BASE] + ([ALLERGEN_LIMIT] if any("알레르기" in l for l in lines) else [])
    if r["unconfirmed"]:
        limits.append(f"사전과 연결되지 않은 성분이 {r['unconfirmed']}개 있어요.")
    return {
        "answer": body,
        "answer_class": "caution" if sensitive else "factual",
        "intent": "sensitive_check" if sensitive else "product_ingredients",
        "states": {"pink": "전성분에 표시된 성분만 확인해 볼게요.", "purple": "향료·알레르기 표기 확인 중..."},
        # 문장에 쓴 분류 이름도 facts에 남긴다 (output_guard 성분 이름 검사, v1.9)
        "facts": {**{k: v for k, v in r.items() if k != "ok"}, "product_source": source,
                  "checked_categories": [c for c in CHECK_CATEGORIES if c in body]},
        "actions": navigate_to.action("product_detail", {"product_id": r["product"]["product_id"]}),
        "limits": limits,
        "must_say": [MUST_SAY] if sensitive else [],
    }


def product_question_item(db: Session, message: str, product_id: int | None, target_product_id: int | None,
                          user_id: int | None = None) -> dict:
    who = get_product_ingredients.resolve(db, message, product_id, target_product_id, user_id)
    if "candidates" in who:
        return {"answer": "어떤 제품인지 골라 주세요.", "answer_class": "ask_back", "intent": "product_ingredients",
                "states": {"pink": "어떤 제품인지 확인해 볼게요.", "purple": "제품 DB 검색 중..."},
                "facts": {"candidates": [c["product_id"] for c in who["candidates"]]},
                "actions": [{"type": "pick_product", "key": "product_pick", **c} for c in who["candidates"]][:MAX_ACTIONS],
                "limits": []}
    r = get_product_ingredients.run(db, who["product_id"]) if "product_id" in who else {"ok": True, "found": False}
    if not r.get("found"):
        return {"answer": NOT_FOUND_ANSWER, "answer_class": "cannot_confirm", "intent": "product_lookup_fail",
                "states": {"pink": "어떤 제품인지 확인해 볼게요.", "purple": "제품 DB 검색 중..."},
                "facts": {"found": False}, "actions": [], "limits": []}
    if not r["ok"]:
        return compare_error_item(r["error_code"])
    return product_facts_item(r, message, who.get("source", "name"))


NAV_Q_RE = re.compile(r"어디서|어디에서|어디로|어디 ?있|어떻게 가|화면|이동|보러|가려면|메뉴")
# 위치 질문 → (이동 key, 안내 문장). 위에서부터 먼저 맞는 것.
NAV_PLACES = [
    (re.compile(r"담|추가|등록"), "search", "제품 담기는 검색 화면에서 할 수 있어요."),
    (re.compile(r"루틴|분석|비교|교체"), "routine_analysis", "루틴 분석과 제품 비교는 통합 분석 화면에서 할 수 있어요."),
    (re.compile(r"화장대"), "my_vanity", "내 화장대 화면에서 담은 제품을 볼 수 있어요."),
    (re.compile(r"성분"), None, "성분은 아래 메뉴의 성분 검색에서 찾아볼 수 있어요."),  # v1.8: 성분 번호 없으면 버튼 없음
]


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


def _compare_flow(db, user_id, product_id, compare_product_id) -> dict:
    if product_id is None:
        return {"answer": "비교할 제품 화면에서 다시 물어봐 주세요. 보고 있는 제품을 기준으로 비교해요.",
                "answer_class": "ask_back", "intent": "product_compare", "facts": {}, "actions": [], "limits": []}
    if compare_product_id is None:
        return compare_ask_item(db, user_id, product_id)
    result = compare_products.run(db, user_id, product_id, compare_product_id)
    return compare_item(result, compare_variant(user_id)) if result["ok"] else compare_error_item(result["error_code"])


def _vanity_flow(db, user_id, ingredient: str) -> dict | None:
    result = search_my_vanity.run(db, user_id, ingredient)
    if result["ok"]:
        return vanity_search_item(result)
    if result["error_code"] == "VANITY_EMPTY":
        return vanity_empty_item()
    return None


VANITY_Q_RE = re.compile(r"화장대|내 제품|내 화장품|내 거|내꺼|보유")


def keyword_item(message, db, user_id, product_id, compare_product_id, target_product_id) -> dict | None:
    """키워드 라우팅 (§5.4 v2.0 라우팅 A의 1단계). 못 잡으면 None."""
    if not compare_product_id and not target_product_id:
        nav = navigation_item(message)
        if nav:
            return nav
    if compare_product_id or COMPARE_RE.search(message):
        return _compare_flow(db, user_id, product_id, compare_product_id)
    if VANITY_Q_RE.search(message):
        found = search_my_vanity.find_ingredient_in_text(db, message)
        if found:
            item = _vanity_flow(db, user_id, found[1])
            if item:
                return item
    if target_product_id or SENSITIVE_RE.search(message) or PRODUCT_Q_RE.search(message):
        return product_question_item(db, message, product_id, target_product_id, user_id)
    return None


OUT_OF_SCOPE = {"answer": "이브는 화장대 제품의 성분·비교·화면 위치만 도와드릴 수 있어요. 아래 추천 질문을 눌러 보세요.",
                "answer_class": "cannot_confirm", "intent": "out_of_scope", "facts": {}, "actions": [], "limits": []}


def router_item(message, db, user_id, product_id) -> tuple[dict | None, str | None]:
    """키워드가 못 잡은 질문: Gemini가 도구를 고르고, 실행·검증은 우리 코드 (§5.4 v2.0 라우팅 A의 2단계)."""
    if not usage.count_call(db):
        return None, None
    try:
        choice, reply = gemini_client.route(message, has_screen_product=product_id is not None)
    except gemini_client.GeminiError:
        return None, None
    tool, args = choice["tool"], choice["args"]
    if tool == "search_my_vanity" and isinstance(args.get("ingredient"), str):
        found = search_my_vanity.find_ingredient_in_text(db, args["ingredient"]) or \
            search_my_vanity.find_ingredient_in_text(db, message)
        item = _vanity_flow(db, user_id, found[1]) if found else None
        return (item or {**OUT_OF_SCOPE, "answer": "그 성분은 성분 사전에서 확인하지 못했어요. 성분 이름을 다시 확인해 주세요."}), reply.model
    if tool == "get_product_ingredients":
        name = args.get("product_name") if isinstance(args.get("product_name"), str) else ""
        return product_question_item(db, f"{name} {message}".strip(), product_id, None, user_id), reply.model
    if tool == "compare_products":
        return _compare_flow(db, user_id, product_id, None), reply.model
    if tool == "navigate_to" and args.get("key") in ("my_vanity", "routine_analysis", "search"):
        return {"answer": "아래 버튼으로 이동할 수 있어요.", "answer_class": "factual", "intent": "navigation",
                "facts": {"nav_key": args["key"]}, "actions": navigate_to.action(args["key"]), "limits": []}, reply.model
    return OUT_OF_SCOPE, reply.model


RENDER_CLASSES = ("factual", "caution")  # cannot_confirm·ask_back·위치 안내는 Gemini를 부르지 않음 (§3.5)


def asked_ingredients(db, message: str) -> list[str]:
    found = search_my_vanity.find_ingredient_in_text(db, message)
    return [found[1], found[2]] if found else []


def live_render(item: dict, message: str, db, user_id) -> tuple[dict, str, str | None]:
    """Gemini 문장화 → output_guard. 통과하면 (Gemini 문장, live), 아니면 (템플릿, template)."""
    if item.get("answer_class") not in RENDER_CLASSES or item.get("intent") == "navigation":
        return item, "template", None
    if not usage.count_call(db):
        return item, "template", None
    try:
        reply = gemini_client.render(item, message)
    except gemini_client.GeminiError:
        return item, "template", None
    result = output_guard.validate_output(
        reply.text, answer_class=item["answer_class"], facts=item.get("facts") or {},
        must_say=item.get("must_say") or [], limits=item.get("limits") or [],
        dictionary=search_my_vanity.load_ingredient_names(db).keys(), asked_ingredients=asked_ingredients(db, message))
    if result.ok:
        return {**item, "answer": reply.text}, "live", reply.model
    mock = load_mock()
    output_guard.save_violations(db, intent=item.get("intent"), answer_class=item["answer_class"], model=reply.model,
                                 variant=(item.get("facts") or {}).get("variant"), violations=result.violations,
                                 data_version=mock.get("data_version", ""), rule_version=mock.get("rule_version", ""))
    return item, "template", reply.model


def answer(message: str, conversation_id: str | None, db: Session | None = None, user_id: int | None = None,
           product_id: int | None = None, compare_product_id: int | None = None,
           target_product_id: int | None = None, reply_to: dict | None = None) -> dict:
    started = time.perf_counter()
    mode = chatbot_mode()
    effective_message = message
    if reply_to and isinstance(reply_to, dict) and reply_to.get("text_preview"):
        preview = reply_to["text_preview"][:50].replace("\n", " ")
        effective_message = f"[참고: '{preview}'] {message}"

    if mode not in ("template", "live") or db is None:
        return _pack(_mock_item(effective_message), "mock", conversation_id, started)
    item = keyword_item(effective_message, db, user_id, product_id, compare_product_id, target_product_id)
    use_gemini = mode == "live" and gemini_client.api_key() is not None and usage.allow_question(db, user_id)
    model = None
    if item is None and use_gemini:
        item, model = router_item(effective_message, db, user_id, product_id)
    if item is None:  # 키워드도 Gemini도 못 잡음 → 시연 고정 답 또는 추천 질문 안내
        return _pack(_mock_item(effective_message), "mock", conversation_id, started)
    out_mode = "template"
    if use_gemini:
        item, out_mode, render_model = live_render(item, effective_message, db, user_id)
        model = render_model or model
    packed = _pack(item, out_mode, conversation_id, started)
    packed["model"] = model
    return packed

"""도구 ② get_product_ingredients — 제품 하나의 전성분 사실 조회 (명세서 §4.3.2, §1.5 v1.6 결정).

- 제품 정하기: 되묻기에서 고른 제품 > 질문 속 제품명 > 보고 있는 화면 제품.
  질문 속 제품명은 사이트 검색(`products.search_products`, 낱말이 모두 들어 있는 제품)으로 찾는다.
  1개면 바로, 2개 이상이면 되묻기(후보 최대 8개), 0개면 Q4 "확인하지 못했어요".
- 사실은 사이트 제품 상세와 같은 `products.get_product_facts`에서만 꺼낸다. 성분을 추측하지 않는다.
- 말라세지아 관련 정보는 고객 응답에 넣지 않는다 (명세서 §4.3.2-1). capture_id(사진 캡처)는 고도화(§1.6).
"""

import re

from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session

from backend.common.errors import AppError
from backend.features.chatbot.tools import search_my_vanity
from backend.features.products import service as products

SPEC = {
    "name": "get_product_ingredients",
    "description": "제품의 전성분 사실(향료 표기, 알레르기 유발 성분, 오일·실리콘, 기능성, 레티놀 계열·살리실릭애씨드 표기)을 조회한다. DB에 없으면 found:false. 성분을 추측하지 않는다.",
    "parameters": {
        "type": "object",
        "properties": {
            "product_id": {"type": "integer"},
            "product_name": {"type": "string", "description": "질문 속 제품명·브랜드"},
        },
        "required": [],
    },
}

MAX_CANDIDATES = 8
RETINOID_RE = re.compile(r"레티(놀|닐|날|노)|트레티노인")
SALICYLIC_RE = re.compile(r"살리실릭애씨드|살리실산")
# 제품명 검색에서 뺄 낱말 (성분·질문 낱말이 제품명 검색을 좁히지 않게)
STOP_WORDS = re.compile(r"^(오일|실리콘|향료|향|알레르기|성분|전성분|기능성|레티놀|살리실|들어|있어|있나|있어요|있나요|돼|되나|써도|안전|이|그|저|제품|거|것)")


def _key(s: str) -> str:
    return re.sub(r"\s+", "", s or "").lower()


def find_brand(db: Session, message: str) -> str | None:
    """질문 안에 들어 있는 가장 긴 브랜드 이름 (2글자 이상)."""
    compact = _key(message)
    brands = db.execute(text("SELECT DISTINCT brand FROM product")).scalars().all()
    hits = [b for b in brands if b and len(_key(b)) >= 2 and _key(b) in compact]
    return max(hits, key=lambda b: len(_key(b))) if hits else None


def find_products_by_name(db: Session, message: str) -> list[dict] | None:
    """질문 속 제품명 → 사이트 검색 결과. 브랜드가 없으면 None(제품명 없음)."""
    brand = find_brand(db, message)
    if brand is None:
        return None
    words = [w for w in re.findall(r"[0-9A-Za-z가-힣]+", message)
             if len(w) >= 2 and _key(w) not in _key(brand) and not STOP_WORDS.match(w)]
    query = []
    for w in words:  # 결과가 남는 낱말만 더해 좁힌다 (사이트 검색 규칙 그대로)
        if products.search_products(db, q=" ".join(query + [w]), brand=brand, size=1)["total"]:
            query.append(w)
    return products.search_products(db, q=" ".join(query) or None, brand=brand, size=MAX_CANDIDATES)["items"]


def _dedupe_same_ingredients(db: Session, found: list[dict], prefer: set[int]) -> list[dict]:
    """v1.7 결정: 전성분이 완전히 같은 후보는 하나로 묶는다. 묶음 안에서는 화면·화장대 제품을 대표로."""
    ids = [p["product_id"] for p in found]
    raw = dict(db.execute(text("SELECT product_id, ingredients_raw FROM product WHERE product_id IN :ids")
                          .bindparams(bindparam("ids", expanding=True)), {"ids": ids}).all())
    groups: dict[str, dict] = {}
    for p in found:
        key = raw.get(p["product_id"]) or f"#{p['product_id']}"  # 전성분 없으면 묶지 않음
        if key not in groups or (p["product_id"] in prefer and groups[key]["product_id"] not in prefer):
            groups[key] = p
    return list(groups.values())


def resolve(db: Session, message: str, product_id: int | None, target_product_id: int | None,
            user_id: int | None = None, *, vanity_product_ids: list[int] | None = None) -> dict:
    """어떤 제품인지 정한다. {"product_id", "source"} 또는 {"candidates"} 또는 {"found": False}.

    source: picked(되묻기에서 고름) · name(질문 속 제품명) · screen(보고 있는 화면 제품).
    """
    if target_product_id is not None:
        return {"product_id": target_product_id, "source": "picked"}
    found = find_products_by_name(db, message)
    if found is not None:
        try:
            vanity, _ = search_my_vanity.vanity_product_ids(db, user_id, vanity_product_ids)
        except TypeError:
            vanity, _ = search_my_vanity.vanity_product_ids(db, user_id)
        prefer = set(vanity) | ({product_id} if product_id is not None else set())
        found = _dedupe_same_ingredients(db, found, prefer)
        mine = [p for p in found if p["product_id"] in prefer]
        if len(found) == 1 or len(mine) == 1:  # v1.7: 하나뿐이거나, 화면·화장대 제품이 하나면 그걸로
            return {"product_id": (found if len(found) == 1 else mine)[0]["product_id"], "source": "name"}
        return {"candidates": [{"product_id": p["product_id"],
                                "label": f"{p['brand']} {p.get('clean_name') or p['product_name']}" + (f" {p['volume']}" if p.get("volume") else "")}
                               for p in found]}
    if product_id is not None:
        return {"product_id": product_id, "source": "screen"}
    return {"found": False}


def run(db: Session, product_id: int) -> dict:
    try:
        f = products.get_product_facts(db, product_id)
    except AppError as e:
        if e.code == "PRODUCT_NOT_FOUND":
            return {"ok": True, "found": False}
        raise
    p = f["product"]
    ings = f["ingredients"]
    if not ings:
        return {"ok": False, "found": True, "error_code": "NO_INGREDIENTS", "product_id": product_id}
    order_of = {i["raw_ingredient_name"]: i["ingredient_order"] for i in ings}
    allergens = sorted(({"name": a["allergen_name"], "order": order_of.get(a["raw_ingredient_name"])} for a in f["allergens"]),
                       key=lambda a: a["order"] or 999)
    names = [i["standard_name"] or i["raw_ingredient_name"] for i in ings]
    oils = f["oil_ingredients"] or {}
    return {
        "ok": True,
        "found": True,
        "product": {"product_id": p["product_id"], "name": f"{p['brand']} {p.get('clean_name') or p['product_name']}",
                    "category": p["category"]},
        "ingredient_total": len(ings),
        "unconfirmed": sum(1 for i in ings if i["ingredient_id"] is None),
        "fragrance": {"status": f["fragrance_status"],
                      "orders": [i["ingredient_order"] for i in ings if i["raw_ingredient_name"] in f["fragrance_names"]]},
        "allergens": allergens,
        "allergen_count": len(allergens),
        "oil_count": len(oils.get("oil") or []),
        "oil_names": list(oils.get("oil") or [])[:3],  # 결론 문장의 예시 이름 (팀 리뷰 1·20번: 개수·이름)
        "essential_oil_count": len(oils.get("essential_oil") or []),
        "silicone_count": len(oils.get("silicone") or []),
        "functional_tags": [t["function_name"] for t in f["functional_tags"] or []],
        "functional_check_status": f["functional_check_status"],
        "functional_checked_at": f["functional_checked_at"],
        "ingredients": [{"ingredient_id": i["ingredient_id"], "name": i["standard_name"] or i["raw_ingredient_name"],
                         "order": i["ingredient_order"]} for i in ings],
        "retinoid_names": [n for n in names if RETINOID_RE.search(n)],
        "salicylic_listed": any(SALICYLIC_RE.search(n) for n in names),
    }

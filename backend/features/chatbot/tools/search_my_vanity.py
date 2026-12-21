"""도구 ① search_my_vanity — 내 화장대에서 성분이 든 제품 찾기 (명세서 §4.3.1).

- 성분은 표준 이름 또는 다른 표기(aliases)와 **정확히** 같을 때만 맞춘다 (공백·하이픈 차이만 무시).
- 화장대는 지금 사용자(회원·비회원 쿠키) 본인 것만 읽는다. 사용자가 없거나 비어 있으면
  VANITY_EMPTY를 돌려준다 (명세서 §3.0·§4.3.1 v1.4 결정). 시연은 데모 계정으로 로그인해서 한다.
"""

import re

from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session

# 명세서 §3.0 시연 데모 계정 화장대 (참고·테스트용, 코드가 대신 쓰지 않음)
DEMO_VANITY_PRODUCT_IDS = [391, 780, 1775, 124, 551, 15, 945, 1095]

SPEC = {
    "name": "search_my_vanity",
    "description": "사용자의 화장대(보유 제품)에서 성분명으로 제품을 찾는다. '내 화장대에 ~든 거' 질문에만 쓴다.",
    "parameters": {
        "type": "object",
        "properties": {"ingredient": {"type": "string", "description": "성분명 원문 (예: 나이아신아마이드)"}},
        "required": ["ingredient"],
    },
}


def _key(name: str) -> str:
    return "".join(name.split()).replace("-", "").replace(",", "").replace("(", "").replace(")", "").lower()


def load_ingredient_names(db: Session) -> dict[str, tuple[int, str]]:
    """비교용 키 → (ingredient_id, 표준 이름). 표준 이름·영문명·다른 표기를 모두 넣는다."""
    names: dict[str, tuple[int, str]] = {}
    for iid, standard, english, aliases in db.execute(
            text("SELECT ingredient_id, standard_name, english_name, aliases FROM ingredient")):
        for name in [standard, *(english or "").split("|"), *(aliases or "").split("|")]:
            if name and name.strip():
                names.setdefault(_key(name), (iid, standard))
    return names


def find_ingredient_in_text(db: Session, message: str) -> tuple[int, str, str] | None:
    """질문 안에 들어 있는 가장 긴 성분 이름을 찾는다. (ingredient_id, 표준 이름, 질문 속 표기)"""
    found = find_ingredients_in_text(db, message)
    return max(found, key=lambda item: len(item[2])) if found else None


def find_ingredients_in_text(db: Session, message: str) -> list[tuple[int, str, str]]:
    """띄어 쓴 이름도 모두 찾아요. 긴 이름 안에 겹친 짧은 이름은 제외해요."""
    compact = _key(message)
    matches = []
    for key, (iid, standard) in load_ingredient_names(db).items():
        # 향료·향로처럼 두 글자인 등록 이름도 문장 경계를 확인해 찾아요.
        if len(key) < 2:
            continue
        for match in re.finditer(re.escape(key), compact):
            before, after = compact[:match.start()], compact[match.end():]
            # 긴 미등록 이름·오탈자 안의 짧은 별개 성분을 확정하지 않아요.
            left_ok = not before or not before[-1].isalnum() or bool(re.search(r"(?:화장대에|중에|에|내|의|중|이랑|랑|와|과|하고|그리고)$", before))
            right_ok = not after or not after[0].isalnum() or bool(re.match(
                r"(?:들어|들은|든|있는|있어|있나|이랑|으로|성분|제품|함유|찾|몇|순서|역할|배합|이란|란|가|은|는|을|를|와|과|랑|도|무슨|어떤|차이|뭔|뭐|무엇|이(?:$|[?？]|뭐|무엇))", after))
            if left_ok and right_ok:
                matches.append((match.start(), match.end(), iid, standard, key))
    selected = []
    for hit in sorted(matches, key=lambda item: -(item[1] - item[0])):
        if not any(hit[0] < prev[1] and prev[0] < hit[1] for prev in selected):
            selected.append(hit)
    return [(iid, standard, key) for _, _, iid, standard, key in sorted(selected)]


def find_exact_ingredient(db: Session, message: str) -> tuple[int, str] | None:
    """질문 전체가 성분명인지 확인해요. 영문 약어의 마침표는 먼저 보존해요."""
    names = load_ingredient_names(db)
    candidate = message.strip()
    while candidate:
        found = names.get(_key(candidate))
        if found:
            return found
        if candidate[-1] not in '?？!.':
            break
        candidate = candidate[:-1].rstrip()
    return None


def vanity_product_ids(db: Session, user_id: int | None, fallback_product_ids: list[int] | None = None) -> tuple[list[int], str]:
    if user_id is not None:
        rows = db.execute(
            text("SELECT product_id FROM user_vanity_product WHERE user_id = :uid ORDER BY added_at"), {"uid": user_id}
        ).scalars().all()
        if rows:
            return list(rows), "user"
    if fallback_product_ids:
        valid_ids = [int(pid) for pid in fallback_product_ids if isinstance(pid, int) or (isinstance(pid, str) and str(pid).isdigit())]
        if valid_ids:
            existing = db.execute(
                text("SELECT product_id FROM product WHERE product_id IN :ids").bindparams(bindparam("ids", expanding=True)),
                {"ids": valid_ids},
            ).scalars().all()
            existing_set = set(existing)
            filtered = [pid for pid in valid_ids if pid in existing_set]
            if filtered:
                return filtered, "client"
    return [], "none"


def product_names(db: Session, ids: list[int]) -> dict[int, str]:
    """되묻기 버튼용 '브랜드 제품명'."""
    if not ids:
        return {}
    rows = db.execute(
        text("SELECT product_id, brand, COALESCE(clean_name, product_name) AS name FROM product WHERE product_id IN :ids")
        .bindparams(bindparam("ids", expanding=True)), {"ids": ids}).mappings().all()
    return {r["product_id"]: f"{r['brand']} {r['name']}" for r in rows}


def run(db: Session, user_id: int | None, ingredient: str, fallback_product_ids: list[int] | None = None, **kwargs) -> dict:
    names = load_ingredient_names(db)
    hit = names.get(_key(ingredient or ""))
    if hit is None:
        return {"ok": False, "error_code": "INGREDIENT_UNRESOLVED", "query": ingredient}
    ingredient_id, standard = hit

    client_ids = fallback_product_ids if fallback_product_ids is not None else kwargs.get("vanity_product_ids")
    try:
        product_ids, source = vanity_product_ids(db, user_id, client_ids)
    except TypeError:
        product_ids, source = vanity_product_ids(db, user_id)
    if not product_ids:
        return {"ok": False, "error_code": "VANITY_EMPTY", "message": "화장대에 담긴 제품이 없어요."}
    rows = db.execute(
        text(
            "SELECT p.product_id, p.brand, COALESCE(p.clean_name, p.product_name) AS name, p.category,"
            " MIN(pi.ingredient_order) AS ingredient_order"
            " FROM product p JOIN product_ingredient pi ON pi.product_id = p.product_id"
            " WHERE p.product_id IN :ids AND pi.ingredient_id = :iid"
            " GROUP BY p.product_id, p.brand, COALESCE(p.clean_name, p.product_name), p.category"
            " ORDER BY ingredient_order, p.product_id"
        ).bindparams(bindparam("ids", expanding=True)),
        {"ids": product_ids, "iid": ingredient_id},
    ).mappings().all()
    results = [
        {"product_id": r["product_id"], "brand": r["brand"], "product_name": r["name"],
         "category": r["category"], "order": r["ingredient_order"]}
        for r in rows
    ]
    matched = {r["product_id"] for r in results}
    return {
        "ok": True,
        "vanity_source": source,
        "vanity_count": len(product_ids),
        "ingredient": {"query": ingredient, "ingredient_id": ingredient_id, "standard_name": standard},
        "matched_products": len(results),
        "results": results,
        "not_matched": [pid for pid in product_ids if pid not in matched],
    }

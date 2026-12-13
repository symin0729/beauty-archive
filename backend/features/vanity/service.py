"""vanity 기능의 핵심 로직 (공통규칙 3.2). 다른 기능은 화장대 DB를 직접 읽지 않고 이 파일 함수만 부른다.

- 4-3 내 화장대: get_vanity()
- 4-4 화장대에 추가 (+ 루틴에 넣기): add_product()
- 4-5·4-20 화장대에서 삭제: delete_products()
- 4-6 루틴에 넣기: put_in_routine()
- 4-7 루틴에서 빼기: remove_from_routine()

루틴 단계는 제품 category로 자동으로 정한다 (AC-19). 한 단계에 제품 1개.
화장대에서 지우면 모든 루틴에서도 빠지고, 루틴에서 빼면 화장대에는 남는다 (화면설계서 2-8).
"""

from sqlalchemy.orm import Session

from backend.common.clock import now_iso
from backend.common.errors import AppError
from backend.config import CATEGORY_LABELS, ROUTINE_LABELS, ROUTINE_STEPS, ROUTINE_TYPES
from backend.features.products import service as products_service
from backend.features.vanity import repository


def count_products(db: Session, user_id: int) -> int:
    """내 화장대 제품 수 (4-3 `vanity_count`와 같은 값)."""
    return repository.count_products(db, user_id)


def product_ids(db: Session, user_id: int | None) -> list[int]:
    """내 화장대 제품 번호. 사용자가 없으면 []."""
    if user_id is None:
        return []
    return repository.select_product_ids(db, user_id)


# ── 읽기 ─────────────────────────────────────────────────


def _routine_map(db: Session, user_id: int) -> dict[str, dict[str, int]]:
    """{routine_type: {category: product_id}}"""
    result: dict[str, dict[str, int]] = {rt: {} for rt in ROUTINE_TYPES}
    for item in repository.select_routine_items(db, user_id):
        result[item["routine_type"]][item["category"]] = item["product_id"]
    return result


def _routine(routine_type: str, steps: dict[str, int], cards: dict[int, dict]) -> dict:
    """4-3 routines 한 개: 5단계 항상, 빈 단계는 product: null."""
    return {
        "routine_type": routine_type,
        "steps": [{"category": c, "product": cards.get(steps[c]) if c in steps else None} for c in ROUTINE_STEPS],
        "count": len(steps),
    }


def get_vanity(db: Session, user_id: int) -> dict:
    """4-3 내 화장대."""
    owned = repository.select_vanity(db, user_id)  # 최근 추가 순
    cards = {c["product_id"]: c for c in products_service.get_summaries(db, [o["product_id"] for o in owned])}
    routines = _routine_map(db, user_id)
    in_routine = {pid for steps in routines.values() for pid in steps.values()}

    # 그 외 보유 제품: 루틴 단계 순서, 그 밖의 카테고리는 맨 뒤 (처음 나온 순)
    groups: dict[str, list[dict]] = {}
    for o in owned:
        card = cards.get(o["product_id"])
        if card is None or o["product_id"] in in_routine:
            continue
        groups.setdefault(card["category"], []).append({"product": card, "added_at": o["added_at"]})
    order = [c for c in ROUTINE_STEPS if c in groups] + [c for c in groups if c not in ROUTINE_STEPS]

    return {
        "routines": [_routine(rt, routines[rt], cards) for rt in ROUTINE_TYPES],
        "other_products": [{"category": c, "items": groups[c]} for c in order],
        "vanity_count": len(owned),
    }


def routines_of(db: Session, user_id: int) -> dict[int, list[str]]:
    """{product_id: [그 제품이 들어 있는 루틴]} (선택 삭제 화면·확인 문구용)."""
    result: dict[int, list[str]] = {}
    for rt, steps in _routine_map(db, user_id).items():
        for pid in steps.values():
            result.setdefault(pid, []).append(rt)
    return result


# ── 확인 ─────────────────────────────────────────────────


def _product(db: Session, product_id: int) -> dict:
    found = products_service.get_summaries(db, [product_id])
    if not found:
        raise AppError("PRODUCT_NOT_FOUND")
    return found[0]


def _check_routine_type(routine_type: str) -> None:
    if routine_type not in ROUTINE_TYPES:
        raise AppError("INVALID_REQUEST", message="루틴은 메인, 서브 1, 서브 2 중에서 골라 주세요.")


def _occupied(db: Session, routine_type: str, category: str, current_id: int, new: dict) -> AppError:
    """4-6 ROUTINE_STEP_OCCUPIED (바꿀지 물어보기)."""
    current = _product(db, current_id)
    message = (
        f"{ROUTINE_LABELS[routine_type]} {CATEGORY_LABELS[category]} 자리에 '{current['product_name']}'가 있어요. "
        f"'{new['product_name']}'로 바꿀까요?"
    )
    details = {"routine_type": routine_type, "category": category, "current_product": current, "new_product": new}
    return AppError("ROUTINE_STEP_OCCUPIED", message=message, details=details)


def slots_for(db: Session, user_id: int, category: str) -> list[dict]:
    """넣을 루틴 고르기(화면설계서 8-7): 루틴마다 그 단계의 지금 제품 (없으면 None)."""
    routines = _routine_map(db, user_id)
    result = []
    for rt in ROUTINE_TYPES:
        pid = routines[rt].get(category)
        result.append({"routine_type": rt, "current_product": _product(db, pid) if pid else None})
    return result


# ── 쓰기 ─────────────────────────────────────────────────


def add_product(db: Session, user_id: int, product_id: int, routine_types: list[str], replace: bool = False) -> dict:
    """4-4 화장대에 추가하고, 고른 루틴에도 넣는다. 오류가 나면 아무것도 저장하지 않는다."""
    product = _product(db, product_id)
    if product_id in repository.select_product_ids(db, user_id):
        raise AppError("ALREADY_IN_VANITY")
    chosen = []
    for rt in routine_types:
        _check_routine_type(rt)
        if rt not in chosen:
            chosen.append(rt)
    category = product["category"]
    if chosen and category not in ROUTINE_STEPS:
        raise AppError("CATEGORY_NOT_IN_ROUTINE")

    routines = _routine_map(db, user_id)
    replaced = []
    for rt in chosen:
        current = routines[rt].get(category)
        if current is not None:
            if not replace:
                raise _occupied(db, rt, category, current, product)
            replaced.append({"routine_type": rt, "category": category, "product_id": current})

    now = now_iso()
    repository.insert_vanity(db, user_id, product_id, now)
    for rt in chosen:
        repository.put_routine_item(db, user_id, rt, category, product_id, now)
    db.commit()
    return {"product": product, "added_at": now, "routine_types": chosen, "replaced": replaced}


def delete_products(db: Session, user_id: int, product_ids_: list[int]) -> dict:
    """4-20 (4-5도 이것을 씀) 화장대에서 지우고 루틴에서도 뺀다. 하나라도 없으면 아무것도 안 지운다."""
    ids = list(dict.fromkeys(product_ids_))
    if not ids:
        raise AppError("INVALID_REQUEST", message="삭제할 제품을 골라 주세요.")
    owned = set(repository.select_product_ids(db, user_id))
    if any(pid not in owned for pid in ids):
        raise AppError("NOT_IN_VANITY")
    in_routines = routines_of(db, user_id)
    removed = [{"product_id": pid, "routine_types": in_routines[pid]} for pid in ids if pid in in_routines]
    repository.delete_vanity(db, user_id, ids)
    db.commit()
    return {"deleted_product_ids": ids, "removed_from_routines": removed}


def delete_message(db: Session, user_id: int, product_ids_: list[int]) -> str:
    """삭제 확인 화면 질문 (API 명세서 5장 `POST /vanity/delete`)."""
    ids = list(dict.fromkeys(product_ids_))
    cards = {c["product_id"]: c for c in products_service.get_summaries(db, ids)}
    in_routines = routines_of(db, user_id)
    notes = [
        f"'{cards[pid]['product_name']}'는 {'·'.join(ROUTINE_LABELS[rt] for rt in in_routines[pid])}에도"
        for pid in ids
        if pid in in_routines and pid in cards
    ]
    message = f"{len(ids)}개를 삭제해요."
    if notes:
        message += f" {', '.join(notes)} 들어 있어서 루틴에서도 빠져요."
    return message


def put_in_routine(db: Session, user_id: int, routine_type: str, product_id: int, replace: bool = False) -> dict:
    """4-6 루틴에 넣기. 응답: 그 루틴 한 개 + replaced_product_id."""
    _check_routine_type(routine_type)
    if product_id not in repository.select_product_ids(db, user_id):
        raise AppError("NOT_IN_VANITY")
    product = _product(db, product_id)
    category = product["category"]
    if category not in ROUTINE_STEPS:
        raise AppError("CATEGORY_NOT_IN_ROUTINE")
    current = _routine_map(db, user_id)[routine_type].get(category)
    replaced_id = None
    if current != product_id:  # 같은 제품이 이미 있으면 그대로
        if current is not None:
            if not replace:
                raise _occupied(db, routine_type, category, current, product)
            replaced_id = current
        repository.put_routine_item(db, user_id, routine_type, category, product_id, now_iso())
        db.commit()
    return {**get_routine(db, user_id, routine_type), "replaced_product_id": replaced_id}


def get_routine(db: Session, user_id: int, routine_type: str) -> dict:
    """4-3 routines 한 개."""
    steps = _routine_map(db, user_id)[routine_type]
    cards = {c["product_id"]: c for c in products_service.get_summaries(db, list(steps.values()))}
    return _routine(routine_type, steps, cards)


def remove_from_routine(db: Session, user_id: int, routine_type: str, product_id: int) -> None:
    """4-7 고른 루틴에서만 뺀다. 화장대와 다른 루틴에는 남는다."""
    _check_routine_type(routine_type)
    if repository.delete_routine_item(db, user_id, routine_type, product_id) == 0:
        raise AppError("NOT_IN_ROUTINE")
    db.commit()

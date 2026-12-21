"""vanity 기능의 핵심 로직 (공통규칙 3.2). 다른 기능은 화장대 DB를 직접 읽지 않고 이 파일 함수만 부른다.

- 4-3 내 화장대: get_vanity()
- 4-4 화장대에 추가 (+ 루틴에 넣기): add_product()
- 4-5·4-20 화장대에서 삭제: delete_products()
- 4-6 루틴에 넣기: put_in_routine()
- 4-7 루틴에서 빼기: remove_from_routine()

루틴 단계는 제품 category로 자동으로 정한다 (AC-19). 한 단계에 제품 1개.
화장대에서 지우면 모든 루틴에서도 빠지고, 루틴에서 빼면 화장대에는 남는다 (화면설계서 2-8).
"""

from datetime import datetime
from sqlalchemy.orm import Session

from backend.common.clock import now_iso
from backend.common.errors import AppError
from backend.config import CATEGORY_LABELS, ROUTINE_LABELS, ROUTINE_STEPS, ROUTINE_TYPES
from backend.features.products import service as products_service
from backend.features.vanity import repository


def _calculate_d_day(expiration_date_str: str | None) -> tuple[int | None, str | None]:
    """유통기한/사용기한 D-day 계산."""
    if not expiration_date_str:
        return None, None
    try:
        clean_str = expiration_date_str.replace(".", "-").strip()
        parts = clean_str.split("-")
        if len(parts) == 3:
            exp_date = datetime(int(parts[0]), int(parts[1]), int(parts[2])).date()
            today = datetime.now().date()
            delta = (exp_date - today).days
            if delta > 0:
                return delta, f"D-{delta}"
            elif delta == 0:
                return 0, "D-Day"
            else:
                return delta, f"D+{abs(delta)}"
    except Exception:
        pass
    return None, None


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
    title = "아침 루틴" if routine_type == "main" else ("저녁 루틴" if routine_type == "sub1" else ("주말 진정" if routine_type == "sub2" else ROUTINE_LABELS.get(routine_type, routine_type)))
    return {
        "routine_type": routine_type,
        "title": title,
        "steps": [{"category": c, "product": cards.get(steps[c]) if c in steps else None} for c in ROUTINE_STEPS],
        "count": len(steps),
    }


def get_vanity(db: Session, user_id: int) -> dict:
    """4-3 내 화장대 (보유 제품 목록 및 아침/저녁 루틴)."""
    owned = repository.select_vanity(db, user_id)  # 최근 추가 순
    pids = [o["product_id"] for o in owned]
    cards = {c["product_id"]: c for c in products_service.get_summaries(db, pids)}
    routine_items = repository.select_routine_items(db, user_id)
    routines: dict[str, dict[str, int]] = {rt: {} for rt in ROUTINE_TYPES}
    in_routine_map: dict[int, list[str]] = {}
    for item in routine_items:
        routines[item["routine_type"]][item["category"]] = item["product_id"]
        in_routine_map.setdefault(item["product_id"], []).append(item["routine_type"])

    # 전체 보유 제품 목록 (메타데이터 및 루틴 배정 상태 포함)
    owned_items = []
    groups: dict[str, list[dict]] = {}
    for o in owned:
        pid = o["product_id"]
        card = cards.get(pid)
        if card is None:
            continue
        rts = in_routine_map.get(pid, [])
        d_day, d_day_label = _calculate_d_day(o.get("expiration_date"))

        # 루틴 라벨
        rt_labels = []
        if "main" in rts:
            rt_labels.append("아침")
        if "sub1" in rts:
            rt_labels.append("저녁")
        if "sub2" in rts and "sub2" not in rt_labels:
            rt_labels.append("서브2")

        is_stored = bool(o.get("is_stored"))
        if is_stored:
            status_code = "stored"
            status_label = "보관중"
        elif rts:
            status_code = "in_use"
            status_label = "사용중"
        else:
            status_code = "unassigned"
            status_label = "미지정"

        item_data = {
            "product": card,
            "added_at": o["added_at"],
            "opened_at": o.get("opened_at"),
            "expiration_date": o.get("expiration_date"),
            "rating": o.get("rating"),
            "user_notes": o.get("user_notes"),
            "season": o.get("season"),
            "is_stored": is_stored,
            "routine_types": rts,
            "routine_labels": rt_labels,
            "d_day": d_day,
            "d_day_label": d_day_label,
            "status_code": status_code,
            "status_label": status_label,
        }
        owned_items.append(item_data)
        groups.setdefault(card["category"], []).append(item_data)

    # other_products: 어떤 루틴에도 들어있지 않은 제품 (카테고리별 순서 유지, 기존 API/테스트 호환)
    in_routine_pids = set(in_routine_map.keys())
    groups_not_in_routine: dict[str, list[dict]] = {}
    for o in owned:
        pid = o["product_id"]
        card = cards.get(pid)
        if card is None or pid in in_routine_pids:
            continue
        groups_not_in_routine.setdefault(card["category"], []).append({
            "product": card,
            "added_at": o["added_at"],
        })

    order_not_in_routine = [c for c in ROUTINE_STEPS if c in groups_not_in_routine] + [c for c in groups_not_in_routine if c not in ROUTINE_STEPS]

    return {
        "routines": [_routine(rt, routines[rt], cards) for rt in ROUTINE_TYPES],
        "owned_items": owned_items,
        "other_products": [{"category": c, "items": groups_not_in_routine[c]} for c in order_not_in_routine],
        "vanity_count": len(owned),
    }


def get_vanity_product_detail(db: Session, user_id: int, product_id: int) -> dict:
    """제품 상세 + 보유 메타데이터 (노트, 평점, 기한, 계절, 루틴 배정)."""
    facts = products_service.get_product_facts(db, product_id)
    v_data = repository.select_vanity_product(db, user_id, product_id)
    rts = routines_of(db, user_id).get(product_id, [])

    d_day, d_day_label = _calculate_d_day(v_data.get("expiration_date") if v_data else None)

    return {
        "product": facts,
        "in_vanity": v_data is not None,
        "vanity_data": v_data,
        "routine_types": rts,
        "is_morning": "main" in rts,
        "is_night": "sub1" in rts,
        "d_day": d_day,
        "d_day_label": d_day_label,
    }


def update_vanity_product_detail(
    db: Session,
    user_id: int,
    product_id: int,
    opened_at: str | None = None,
    expiration_date: str | None = None,
    rating: int | None = None,
    user_notes: str | None = None,
    season: str | None = None,
    is_stored: bool = False,
    is_morning: bool = False,
    is_night: bool = False,
) -> dict:
    """화장대 제품 정보 및 루틴 배정 일괄 저장."""
    product = _product(db, product_id)
    category = product["category"]
    now = now_iso()

    # 화장대에 없으면 먼저 등록
    if product_id not in repository.select_product_ids(db, user_id):
        repository.insert_vanity(db, user_id, product_id, now)

    # 메타데이터 업데이트
    repository.update_vanity_product(
        db,
        user_id,
        product_id,
        opened_at=opened_at or None,
        expiration_date=expiration_date or None,
        rating=rating if rating and 1 <= rating <= 5 else None,
        user_notes=user_notes or None,
        season=season or None,
        is_stored=1 if is_stored else 0,
    )

    # 루틴 배정 동기화 (카테고리가 루틴 단계에 해당할 때)
    if category in ROUTINE_STEPS:
        # 아침 루틴 (main)
        if is_morning:
            repository.put_routine_item(db, user_id, "main", category, product_id, now)
        else:
            repository.delete_routine_item(db, user_id, "main", product_id)

        # 저녁 루틴 (sub1)
        if is_night:
            repository.put_routine_item(db, user_id, "sub1", category, product_id, now)
        else:
            repository.delete_routine_item(db, user_id, "sub1", product_id)

    db.commit()
    return get_vanity_product_detail(db, user_id, product_id)


def add_products_batch(
    db: Session,
    user_id: int,
    items: list[dict],
    replace: bool = True,
) -> dict:
    """여러 제품을 화장대에 한 번에 등록하고 선택된 아침/저녁 루틴에 배정."""
    now = now_iso()
    owned_ids = set(repository.select_product_ids(db, user_id))
    added = []

    for item in items:
        pid = int(item["product_id"])
        rts = item.get("routine_types", [])
        # 표준화: morning -> main, night -> sub1
        norm_rts = []
        for rt in rts:
            if rt in ("morning", "main") and "main" not in norm_rts:
                norm_rts.append("main")
            elif rt in ("night", "sub1") and "sub1" not in norm_rts:
                norm_rts.append("sub1")
            elif rt == "sub2" and "sub2" not in norm_rts:
                norm_rts.append("sub2")

        product = _product(db, pid)
        category = product["category"]

        if pid not in owned_ids:
            repository.insert_vanity(db, user_id, pid, now)
            owned_ids.add(pid)

        # 루틴 단계인 경우 배정
        if category in ROUTINE_STEPS:
            for rt in norm_rts:
                repository.put_routine_item(db, user_id, rt, category, pid, now)

        added.append({"product_id": pid, "product_name": product["product_name"], "routine_types": norm_rts})

    db.commit()
    return {"added_count": len(added), "items": added}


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

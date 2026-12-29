"""products 기능의 핵심 로직 (공통규칙 3.2). FastAPI 코드와 HTML은 넣지 않는다.

- 4-1 제품 검색: search_products()
- 4-2 제품 한 개의 사실 정보(ProductFacts, API 명세서 3-3): get_product_facts()
  제품 간 비교(4-11)와 루틴 분석 #3도 이 함수를 쓴다. 판정은 넣지 않고 데이터에 있는 사실만 담는다.
"""

from urllib.parse import urlparse
import json

from sqlalchemy.orm import Session

from backend.common.clock import now_iso
from backend.common.errors import AppError
from backend.config import CATEGORY_LABELS
from backend.features.products import repository
from backend.features.products.ingredient_text import split_ingredients

DEFAULT_SIZE = 20
MAX_SIZE = 50

# 향료 표기 (공통규칙 2.5.2, 결정표 J4 c, API 명세서 v2.0 3-3):
# 표준 성분 `향료`(23번, 별칭 조합향료·향로·향료료)에 연결된 성분이 있으면 listed. 이름은 전성분 원문 그대로 보여 준다.
# 번호 대신 표준 이름으로 찾는다 (데이터 담당이 번호를 다시 매겨도 그대로 동작).
FRAGRANCE_STANDARD_NAME = "향료"
# 표준 성분에 연결되지 않은 제품(성분 연결 줄이 없음)만 원문 이름으로 대신 본다 (예전 규칙)
FRAGRANCE_NAMES = {"향료"}

# 기능성 고시 성분 (공통규칙 2.5 트랙 A, 12-14 데이터 기준으로 바꿈):
# 식약처 기능성 데이터의 주성분 칸(functional_cosmetics_claim.active_ingredient)에 나온 이름과 맞는 표준 성분.
# 예전에는 손으로 적은 11개였는데, 자외선 차단 성분 등 15개가 빠져 있었다 (12-14 M 확인).
# 기능성 태그 옆 성분 이름과 같은 데이터라, 태그와 🟣 색칠이 어긋나지 않는다. 데이터가 바뀌면 저절로 따라간다.
# 비교 표 🟣, 루틴 분석 🟠 겹침, 성분 검색·상세의 "기능성 고시 성분" 표시에 쓴다.
# 식약처 표기가 사전 표기와 다르면 성분 사전 다른 표기 칸(aliases)에 넣는다 (예: 3-O-에칠아스코베이트, 12-15 M-22).


def _no_space(name: str) -> str:
    """띄어쓰기만 무시하고 비교. 예: '…벤조일헥실 벤조에이트' = '…벤조일헥실벤조에이트'."""
    return name.replace(" ", "")


def functional_ingredient_names(db: Session) -> frozenset[str]:
    """기능성 고시 성분의 표준 이름들. 주성분 칸 이름이 표준 이름이나 다른 표기와 (띄어쓰기 빼고) 같으면 그 성분."""
    reported = set()
    for value in repository.select_active_ingredient_texts(db):
        for name in value.split("|"):
            name = name.strip()
            if name:
                reported.add(_no_space(name))
    names = set()
    for row in repository.select_ingredient_names(db):
        candidates = [row["standard_name"], *(row["aliases"] or "").split("|")]
        if any(_no_space(c.strip()) in reported for c in candidates if c.strip()):
            names.add(row["standard_name"])
    return frozenset(names)


def search_products(
    db: Session,
    q: str | None = None,
    brand: str | None = None,
    category: str | None = None,
    page: int = 1,
    size: int = DEFAULT_SIZE,
    sort: str = "default",
    functional: str | None = None,
    allergen_free: bool = False,
) -> dict:
    """4-1. 검색어의 낱말(띄어쓰기로 나눔)이 모두 제품명이나 브랜드에 들어 있으면 찾는다.

    검색어가 없으면 전체 목록. 결과가 없어도 오류가 아니다 (items: [], total: 0).
    """
    words = (q or "").split()
    items, total = repository.search(
        db,
        words,
        (brand or "").strip() or None,
        (category or "").strip() or None,
        size,
        (page - 1) * size,
        sort=sort,
        functional=functional,
        allergen_free=allergen_free,
    )
    return {"items": items, "total": total, "page": page, "size": size}


def explore_products(
    db: Session,
    q: str,
    ingredient_ids: list[int],
    category: str | None = None,
    page: int = 1,
    size: int = DEFAULT_SIZE,
    require_ingredient_match: bool = False,
    sort: str = "default",
    functional: str | None = None,
    allergen_free: bool = False,
) -> dict:
    """홈 검색(explore) 제품 결과: 4-1처럼 제품명·브랜드로 맞은 제품 + 검색어로 찾은 성분이 전성분에 든 제품.

    제품명·브랜드로 맞은 제품이 먼저. 성분으로만 맞은 제품에는 `matched_ingredient`(전성분에서 가장 앞에 나오는
    맞은 성분의 표준 이름), 제품명·브랜드로 맞으면 `null`. 성분 번호는 화면이 정해 넘긴다 (많은 제품에 든 성분 몇 개).
    require_ingredient_match: True이면 성분 칩을 직접 선택하여 해당 성분이 든 제품만 필터링하는 경우.
    """
    words = q.split()
    items, total = repository.search_with_ingredients(
        db,
        words,
        ingredient_ids,
        (category or "").strip() or None,
        size,
        (page - 1) * size,
        require_ingredient_match=require_ingredient_match,
        sort=sort,
        functional=functional,
        allergen_free=allergen_free,
    )
    only_ing = [i["product_id"] for i in items if not i["name_match"]]
    matched = repository.select_first_matched_ingredients(db, only_ing, ingredient_ids)
    for item in items:
        item["matched_ingredient"] = None if item.pop("name_match") else matched.get(item["product_id"])
    return {"items": items, "total": total, "page": page, "size": size}


def get_curated_explore_products(db: Session, size: int = 24, max_per_brand: int = 2) -> list[dict]:
    """2.2 탐색 탭 메인 둘러보기용 제품 목록.
    
    특정 브랜드(AHC 등)가 연속으로 도배되지 않도록:
    - 동일 브랜드는 최대 max_per_brand(2개)까지만 골고루 노출
    """
    candidates, _ = repository.search(db, words=[], brand=None, category=None, limit=120, offset=0)
    brand_counts: dict[str, int] = {}
    curated: list[dict] = []

    for item in candidates:
        brand = item.get("brand") or "기타"
        if brand_counts.get(brand, 0) >= max_per_brand:
            continue
        curated.append(item)
        brand_counts[brand] = brand_counts.get(brand, 0) + 1
        if len(curated) >= size:
            break

    return curated


def get_summaries(db: Session, product_ids: list[int]) -> list[dict]:
    """번호 순서대로 제품 카드 정보 (ProductSummary). 없는 번호는 빠진다."""
    found = repository.select_summaries(db, product_ids)
    return [found[pid] for pid in product_ids if pid in found]


def fragrance_info(ingredients: list[dict], ingredients_raw: str | None) -> tuple[str, list[str]]:
    """향료 표기 (공통규칙 1.5·2.5.2): (listed / not_listed / unknown, 원문 이름 목록).

    표준 성분 `향료`에 연결된 성분이 있으면 listed, 이름은 원문 순서대로. 전성분이 없으면 unknown.
    표준 성분에 연결되지 않은 성분은 원문이 정확히 "향료"일 때만 센다 (연결 전 데이터를 위한 예전 규칙).
    """
    if not split_ingredients(ingredients_raw):
        return "unknown", []
    names = [
        i["raw_ingredient_name"]
        for i in ingredients
        if i["standard_name"] == FRAGRANCE_STANDARD_NAME
        or (i["ingredient_id"] is None and i["raw_ingredient_name"].strip() in FRAGRANCE_NAMES)
    ]
    return ("listed" if names else "not_listed"), names


OIL_TYPES = ("oil", "essential_oil", "silicone", "solubilizer")  # 공통규칙 1.5 oil_type, 화면 4줄 순서


def _oil_ingredients(db: Session, product_id: int, ingredients_raw: str | None, *, rows: list[dict] | None = None) -> dict[str, list[str]] | None:
    """v2.4 오일류 4줄 (J-6): 종류별 전성분 원문 이름, 원문 순서. 전성분이 없으면 None."""
    if not ingredients_raw:
        return None
    result: dict[str, list[str]] = {t: [] for t in OIL_TYPES}
    for row in (repository.select_oil_ingredients(db, product_id) if rows is None else rows):
        result[row["oil_type"]].append(row["raw_ingredient_name"])
    return result


def _general_tags(db: Session, product_id: int, ingredients_raw: str | None, *, rows: list[dict] | None = None) -> list[dict] | None:
    """v3.0 태그 B (원료적 효능, MVP M11, planning/06 v0.3): 검토 끝난(`verified`) 성분-태그만.

    태그마다 그 태그가 붙은 성분의 전성분 원문 이름, 원문 순서. 전성분이 없으면 None.
    v3.4: `evidences`에 성분마다 문헌 근거 요약 (`ingredient_names`와 같은 순서).
    "이 성분에 연구가 있다"는 정보이고 제품 효과가 아니다 (공통규칙 1.4). 루틴 분석에서는 세지 않는다 (planning/06 #2).
    """
    if not ingredients_raw:
        return None
    tags: dict[str, dict] = {}
    for row in (repository.select_general_tags(db, product_id) if rows is None else rows):
        tag = tags.setdefault(row["function_id"], {
            "function_id": row["function_id"], "function_name": row["function_name"],
            "ingredient_names": [], "evidences": []})
        if row["raw_ingredient_name"] not in tag["ingredient_names"]:
            tag["ingredient_names"].append(row["raw_ingredient_name"])
            tag["evidences"].append({
                "raw_ingredient_name": row["raw_ingredient_name"], "evidence_summary": row["evidence_summary"]})
    return list(tags.values())


def _mark_functional(db: Session, ingredients: list[dict], functional: frozenset[str] | None = None) -> list[dict]:
    """성분마다 기능성 고시 성분인지 표시 (is_functional_ingredient). 미연결 성분은 false."""
    if functional is None:
        functional = functional_ingredient_names(db)
    return [
        {**i, "is_functional_ingredient": i["ingredient_id"] is not None and i["standard_name"] in functional}
        for i in ingredients
    ]


def _ingredients(db: Session, product_id: int, ingredients_raw: str | None, *, rows: list[dict] | None = None) -> list[dict]:
    """성분 목록. 제품-성분 연결이 있으면 그대로, 없으면 원문을 나눠서 모두 unconfirmed로 (빼지 않음)."""
    rows = repository.select_ingredients(db, product_id) if rows is None else rows
    if rows:
        return rows
    return [
        {
            "ingredient_order": order,
            "raw_ingredient_name": name,
            "ingredient_id": None,
            "standard_name": None,
            "mapping_status": "unconfirmed",
        }
        for order, name in enumerate(split_ingredients(ingredients_raw), start=1)
    ]


def _functional_tags(db: Session, product_id: int, check_status: str, *, rows: list[dict] | None = None) -> list[dict]:
    """트랙 A 태그. registered일 때만 채우고, 인정 성분은 가나다순 (API 명세서 3-3)."""
    if check_status != "registered":
        return []
    tags = []
    for row in (repository.select_functional_claims(db, product_id) if rows is None else rows):
        names = [n.strip() for n in (row["active_ingredient"] or "").split("|") if n.strip()]
        tags.append(
            {
                "function_id": row["function_id"],
                "function_name": row["function_name"],
                "ingredient_names": sorted(names),
                # J-5: 성분 칸이 빈칸이면 태그만 보여 줌. "추정"은 성분명에 붙는 표시라 성분이 없으면 끔
                "is_estimated": bool(row["is_estimated"]) and bool(names),
                "source_id": row["source_id"],
                # v3.1 J-2 ⑦: 식약처 사실 정보 그대로 (판정 아님). 번호는 여러 개면 | 로 나뉘어 있음
                "mfds_report_nos": [n.strip() for n in (row["mfds_report_no"] or "").split("|") if n.strip()],
                "spf": (row["spf"] or "").strip() or None,  # 자외선 차단(FT03) 줄만
                "pa": (row["pa"] or "").strip() or None,
            }
        )
    return tags


def get_product_facts(db: Session, product_id: int, *, functional_names: frozenset[str] | None = None, _loaded: dict | None = None) -> dict:
    """4-2 ProductFacts (API 명세서 3-3). 없는 제품이면 PRODUCT_NOT_FOUND."""
    row = repository.select_product(db, product_id) if _loaded is None else _loaded["product"]
    if row is None:
        raise AppError("PRODUCT_NOT_FOUND")
    raw = row["ingredients_raw"] or None
    summary_keys = ("product_id", "product_name", "clean_name", "brand", "category", "volume", "price", "image_url", "verification_status")
    source = repository.select_source(db, row["source_id"]) if _loaded is None else _loaded["source"]
    ingredients = _mark_functional(db, _ingredients(db, product_id, raw, rows=None if _loaded is None else _loaded["ingredients"]), functional_names) if raw else []
    fragrance, fragrance_names = fragrance_info(ingredients, raw)
    return {
        "product": {k: row[k] for k in summary_keys},
        "product_version": row["product_version"],
        "ingredients_raw": raw,
        "ingredients": ingredients,
        "functional_check_status": row["functional_check_status"],
        "functional_checked_at": row["functional_checked_at"],
        "functional_tags": _functional_tags(db, product_id, row["functional_check_status"], rows=None if _loaded is None else _loaded["claims"]),
        "allergens": (repository.select_allergens(db, product_id) if _loaded is None else _loaded["allergens"]) if raw else [],
        "fragrance_status": fragrance,
        "fragrance_names": fragrance_names,
        "oil_ingredients": _oil_ingredients(db, product_id, raw, rows=None if _loaded is None else _loaded["oils"]),
        "general_tags": _general_tags(db, product_id, raw, rows=None if _loaded is None else _loaded["general"]),  # v3.0 태그 B (verified만, M11)
        "source": {"source_url": source["source_url"], "accessed_at": source["accessed_at"]} if source else None,
    }


def get_product_facts_many(db: Session, product_ids: list[int]) -> list[dict]:
    """여러 제품을 묶어 읽어 DB 왕복을 줄여요. 입력 순서·중복은 유지하고 요청 사이에는 보관하지 않아요."""
    if not product_ids:
        return []
    functional = functional_ingredient_names(db)
    loaded = repository.select_facts_many(db, product_ids)
    if any(pid not in loaded for pid in product_ids):
        raise AppError("PRODUCT_NOT_FOUND")
    return [get_product_facts(db, pid, functional_names=functional, _loaded=loaded[pid]) for pid in product_ids]


def validate_product_url(url: str | None) -> bool:
    """제품 정보 URL 유효성 검사 (http:// 또는 https:// 스키마 필수)."""
    if not url or not url.strip():
        return True
    cleaned = url.strip()
    try:
        parsed = urlparse(cleaned)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False


def submit_registration_request(
    db: Session,
    user_id: int,
    brand: str,
    product_name: str,
    category: str,
    product_url: str | None = None,
    comment: str | None = None,
) -> dict:
    """제품 등록 요청 생성 및 유효성 검사."""
    brand = (brand or "").strip()
    product_name = (product_name or "").strip()
    category = (category or "").strip()
    product_url = (product_url or "").strip() or None
    comment = (comment or "").strip() or None

    if not brand or not product_name or not category:
        raise AppError("INVALID_REQUEST", "필수 항목(브랜드명, 제품명, 카테고리)을 모두 입력해 주세요.")

    if category not in CATEGORY_LABELS:
        raise AppError("INVALID_REQUEST", "올바른 카테고리를 선택해 주세요.")

    if product_url and not validate_product_url(product_url):
        raise AppError("INVALID_REQUEST", "올바른 URL 형식(http:// 또는 https://)으로 입력해 주세요.")

    created_at = now_iso()
    request_id = repository.create_registration_request(
        db,
        user_id=user_id,
        brand=brand,
        product_name=product_name,
        category=category,
        product_url=product_url,
        comment=comment,
        created_at=created_at,
    )
    req = repository.get_registration_request(db, request_id, user_id=user_id)
    if not req:
        raise AppError("INVALID_REQUEST", "요청을 저장하지 못했어요.")
    return req


def get_registration_request(db: Session, request_id: int, user_id: int | None = None) -> dict:
    """등록 요청 단건 조회."""
    req = repository.get_registration_request(db, request_id, user_id=user_id)
    if not req:
        raise AppError("INVALID_REQUEST", "등록 요청 내역을 찾을 수 없어요.")
    return req


VALID_REPURCHASE_INTENTS = {"yes", "maybe", "no"}
VALID_SEASONS = {"spring", "summer", "autumn", "winter"}


def determine_season_from_date(date_str: str) -> str:
    """YYYY-MM-DD 날짜에서 계절(spring, summer, autumn, winter)을 산출합니다."""
    try:
        month = int(date_str.split("-")[1])
    except (IndexError, ValueError):
        return "winter"
    if 3 <= month <= 5:
        return "spring"
    if 6 <= month <= 8:
        return "summer"
    if 9 <= month <= 11:
        return "autumn"
    return "winter"


def create_usage_log(
    db: Session,
    user_id: int,
    product_id: int,
    data,
) -> dict:
    """v2 V1: 제품별 사용 기록을 등록합니다."""
    product = repository.select_product(db, product_id)
    if not product:
        raise AppError("PRODUCT_NOT_FOUND", "제품을 찾을 수 없어요.")

    if not (1 <= data.rating <= 5):
        raise AppError("INVALID_REQUEST", "별점은 1점에서 5점 사이여야 해요.")

    if data.repurchase_intent not in VALID_REPURCHASE_INTENTS:
        raise AppError("INVALID_REQUEST", "다시 살 생각은 'yes', 'maybe', 'no' 중 하나여야 해요.")

    recorded_date = data.recorded_date or now_iso()[:10]
    season = data.season or determine_season_from_date(recorded_date)
    if season not in VALID_SEASONS:
        raise AppError("INVALID_REQUEST", "계절은 'spring', 'summer', 'autumn', 'winter' 중 하나여야 해요.")

    feel_tags = data.feel_tags or []
    feel_tags_json = json.dumps(feel_tags, ensure_ascii=False)
    memo = (data.memo or "").strip()
    now_str = now_iso()

    log_id = repository.insert_usage_log(
        db,
        user_id=user_id,
        product_id=product_id,
        rating=data.rating,
        repurchase_intent=data.repurchase_intent,
        feel_tags_json=feel_tags_json,
        recorded_date=recorded_date,
        season=season,
        memo=memo,
        now_str=now_str,
    )
    saved = repository.find_usage_log_by_id(db, log_id)
    if not saved:
        raise AppError("INVALID_REQUEST", "기록을 저장하지 못했어요.")

    saved["feel_tags"] = feel_tags
    return saved


def get_usage_logs(db: Session, user_id: int | None, product_id: int) -> dict:
    """v2 V1: 해당 제품에 대해 사용자가 남긴 사용 기록들을 최신순으로 조회합니다."""
    if not user_id:
        return {"items": [], "total": 0, "latest_rating": None, "latest_repurchase_intent": None}

    rows = repository.find_usage_logs_by_user_and_product(db, user_id, product_id)
    items = []
    for r in rows:
        item = dict(r)
        try:
            item["feel_tags"] = json.loads(item.get("feel_tags") or "[]")
        except Exception:
            item["feel_tags"] = []
        items.append(item)

    latest_rating = items[0]["rating"] if items else None
    latest_repurchase_intent = items[0]["repurchase_intent"] if items else None

    return {
        "items": items,
        "total": len(items),
        "latest_rating": latest_rating,
        "latest_repurchase_intent": latest_repurchase_intent,
    }


def delete_usage_log(db: Session, user_id: int, log_id: int) -> bool:
    """v2 V3: 사용 기록 1건을 삭제합니다."""
    success = repository.delete_usage_log(db, log_id, user_id)
    if not success:
        raise AppError("USAGE_LOG_NOT_FOUND", "삭제할 기록을 찾을 수 없거나 삭제 권한이 없어요.")
    return True


def update_usage_log(
    db: Session,
    user_id: int,
    product_id: int,
    log_id: int,
    data,
) -> dict:
    """v2 V3: 제품별 사용 기록을 수정합니다."""
    product = repository.select_product(db, product_id)
    if not product:
        raise AppError("PRODUCT_NOT_FOUND", "제품을 찾을 수 없어요.")

    log = repository.find_usage_log_by_id(db, log_id)
    if not log or log["user_id"] != user_id or log["product_id"] != product_id:
        raise AppError("USAGE_LOG_NOT_FOUND", "수정할 기록을 찾을 수 없거나 수정 권한이 없어요.")

    if not (1 <= data.rating <= 5):
        raise AppError("INVALID_REQUEST", "별점은 1점에서 5점 사이여야 해요.")

    if data.repurchase_intent not in VALID_REPURCHASE_INTENTS:
        raise AppError("INVALID_REQUEST", "다시 살 생각은 'yes', 'maybe', 'no' 중 하나여야 해요.")

    recorded_date = data.recorded_date or log.get("recorded_date") or now_iso()[:10]
    season = data.season or determine_season_from_date(recorded_date)
    if season not in VALID_SEASONS:
        raise AppError("INVALID_REQUEST", "계절은 'spring', 'summer', 'autumn', 'winter' 중 하나여야 해요.")

    feel_tags = data.feel_tags if data.feel_tags is not None else []
    feel_tags_json = json.dumps(feel_tags, ensure_ascii=False)
    memo = (data.memo or "").strip()
    now_str = now_iso()

    success = repository.update_usage_log(
        db,
        log_id=log_id,
        user_id=user_id,
        product_id=product_id,
        rating=data.rating,
        repurchase_intent=data.repurchase_intent,
        feel_tags_json=feel_tags_json,
        recorded_date=recorded_date,
        season=season,
        memo=memo,
        now_str=now_str,
    )
    if not success:
        raise AppError("USAGE_LOG_NOT_FOUND", "기록을 수정하지 못했어요.")

    saved = repository.find_usage_log_by_id(db, log_id)
    if not saved:
        raise AppError("USAGE_LOG_NOT_FOUND", "수정된 기록을 찾을 수 없어요.")

    try:
        saved["feel_tags"] = json.loads(saved.get("feel_tags") or "[]")
    except Exception:
        saved["feel_tags"] = feel_tags

    return saved


def get_latest_usage_log(db: Session, user_id: int | None, product_id: int) -> dict | None:
    """v2 V4: 특정 제품에 대해 사용자가 남긴 가장 최근 사용 기록을 조회합니다."""
    if not user_id:
        return None
    row = repository.find_latest_usage_log_by_user_and_product(db, user_id, product_id)
    if not row:
        return None
    item = dict(row)
    try:
        item["feel_tags"] = json.loads(item.get("feel_tags") or "[]")
    except Exception:
        item["feel_tags"] = []
    return item


def get_latest_usage_logs_for_products(db: Session, user_id: int | None, product_ids: list[int]) -> dict[int, dict]:
    """v2 V4: 여러 제품에 대해 사용자가 남긴 가장 최근 사용 기록들을 맵으로 반환합니다."""
    if not user_id or not product_ids:
        return {}
    rows = repository.find_latest_usage_logs_for_products(db, user_id, product_ids)
    result = {}
    for pid, r in rows.items():
        item = dict(r)
        try:
            item["feel_tags"] = json.loads(item.get("feel_tags") or "[]")
        except Exception:
            item["feel_tags"] = []
        result[pid] = item
    return result


def get_usage_logs_by_date(db: Session, user_id: int | None, recorded_date: str) -> list[dict]:
    """v2: 특정 날짜에 사용자가 작성한 제품별 사용 기록 목록을 반환합니다 (feel_tags 파싱 포함)."""
    if not user_id or not recorded_date:
        return []
    rows = repository.find_usage_logs_by_user_and_date(db, user_id, recorded_date)
    result = []
    for r in rows:
        item = dict(r)
        try:
            item["feel_tags"] = json.loads(item.get("feel_tags") or "[]")
        except Exception:
            item["feel_tags"] = []
        result.append(item)
    return result


def get_usage_logs_by_dates(db: Session, user_id: int | None, dates: list[str]) -> dict[str, list[dict]]:
    """v2: 여러 날짜에 사용자가 작성한 제품별 사용 기록 목록을 일괄 반환합니다 (N+1 방지)."""
    if not user_id or not dates:
        return {}
    rows = repository.find_usage_logs_by_user_and_dates(db, user_id, dates)
    result: dict[str, list[dict]] = {}
    for r in rows:
        item = dict(r)
        try:
            item["feel_tags"] = json.loads(item.get("feel_tags") or "[]")
        except Exception:
            item["feel_tags"] = []
        d = item["recorded_date"]
        if d not in result:
            result[d] = []
        result[d].append(item)
    return result


def get_product_alternatives(
    db: Session,
    product_id: int,
    category: str | None = None,
    functional: str | None = None,
    same_functional: bool = False,
    allergen_free: bool = False,
    fragrance_free: bool = False,
    min_price: int | None = None,
    max_price: int | None = None,
    sort: str = "default",
    page: int = 1,
    size: int = DEFAULT_SIZE,
) -> dict:
    """v2 D10: 기준 제품에 대한 대체 상품(다른 제품 찾아보기)을 탐색합니다.

    - 기준 제품을 제외하고, 사용자가 선택한 객관적 조건에 부합하는 제품 목록을 반환합니다.
    - same_functional=True인 경우, 기준 제품에 등록된 주 기능성 태그를 기본 필터로 적용합니다.
    - 서비스가 임의로 피부 타입을 단정하여 추천하지 않으며 사실 데이터에 기반합니다.
    """
    base = repository.select_product(db, product_id)
    if not base:
        raise AppError("PRODUCT_NOT_FOUND")

    target_category = category.strip() if category and category.strip() else base["category"]

    target_functional = functional.strip() if functional and functional.strip() else None
    if same_functional and not target_functional:
        claims = repository.select_functional_claims(db, product_id)
        if claims:
            target_functional = claims[0].get("function_id") or claims[0].get("functional_category_id")

    items, total = repository.find_alternatives(
        db,
        base_product_id=product_id,
        category=target_category,
        limit=size,
        offset=(page - 1) * size,
        functional=target_functional,
        allergen_free=allergen_free,
        fragrance_free=fragrance_free,
        min_price=min_price,
        max_price=max_price,
        sort=sort,
    )

    base_summary = {
        "product_id": base["product_id"],
        "product_name": base["product_name"],
        "clean_name": base.get("clean_name"),
        "brand": base["brand"],
        "category": base["category"],
        "volume": base.get("volume"),
        "price": base.get("price"),
        "image_url": base.get("image_url"),
        "verification_status": base.get("verification_status"),
    }

    applied_conditions = {
        "category": target_category,
        "functional": target_functional,
        "allergen_free": allergen_free,
        "fragrance_free": fragrance_free,
        "min_price": min_price,
        "max_price": max_price,
        "sort": sort,
    }

    return {
        "base_product": base_summary,
        "applied_conditions": applied_conditions,
        "items": items,
        "total": total,
        "page": page,
        "size": size,
    }





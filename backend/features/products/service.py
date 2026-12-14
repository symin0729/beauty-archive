"""products 기능의 핵심 로직 (공통규칙 3.2). FastAPI 코드와 HTML은 넣지 않는다.

- 4-1 제품 검색: search_products()
- 4-2 제품 한 개의 사실 정보(ProductFacts, API 명세서 3-3): get_product_facts()
  제품 간 비교(4-11)와 루틴 분석 #3도 이 함수를 쓴다. 판정은 넣지 않고 데이터에 있는 사실만 담는다.
"""

import re
from sqlalchemy.orm import Session

from backend.common.errors import AppError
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

# 식약처 기능성 고시 성분 중 표준 성분 이름과 그대로 맞는 11개 (공통규칙 2.5 트랙 A, API 명세서 v2.0 3-3).
# 비교 표 전성분 🟣 색칠에 쓴다. 결정표 J1 M 제안과 같은 목록이라, J1이 바뀌면 여기만 바꾼다.
FUNCTIONAL_INGREDIENT_NAMES = frozenset({
    "나이아신아마이드", "아데노신", "알부틴", "레티놀", "레티닐팔미테이트", "살리실릭애씨드",
    "아스코빌글루코사이드", "에칠아스코빌에텔", "알파-비사보롤", "징크옥사이드", "티타늄디옥사이드",
})


def search_products(
    db: Session,
    q: str | None = None,
    brand: str | None = None,
    category: str | None = None,
    page: int = 1,
    size: int = DEFAULT_SIZE,
) -> dict:
    """4-1. 검색어의 낱말(띄어쓰기로 나눔)이 모두 제품명이나 브랜드에 들어 있으면 찾는다.

    검색어가 없으면 전체 목록. 결과가 없어도 오류가 아니다 (items: [], total: 0).
    """
    words = (q or "").split()
    items, total = repository.search(
        db, words, (brand or "").strip() or None, (category or "").strip() or None, size, (page - 1) * size
    )
    return {"items": items, "total": total, "page": page, "size": size}


def explore_products(
    db: Session, q: str, ingredient_ids: list[int], category: str | None = None, page: int = 1, size: int = DEFAULT_SIZE
) -> dict:
    """홈 검색(explore) 제품 결과: 4-1처럼 제품명·브랜드로 맞은 제품 + 검색어로 찾은 성분이 전성분에 든 제품.

    제품명·브랜드로 맞은 제품이 먼저. 성분으로만 맞은 제품에는 `matched_ingredient`(전성분에서 가장 앞에 나오는
    맞은 성분의 표준 이름), 제품명·브랜드로 맞으면 `null`. 성분 번호는 화면이 정해 넘긴다 (많은 제품에 든 성분 몇 개).
    """
    words = q.split()
    items, total = repository.search_with_ingredients(
        db, words, ingredient_ids, (category or "").strip() or None, size, (page - 1) * size
    )
    only_ing = [i["product_id"] for i in items if not i["name_match"]]
    matched = repository.select_first_matched_ingredients(db, only_ing, ingredient_ids)
    for item in items:
        item["matched_ingredient"] = None if item.pop("name_match") else matched.get(item["product_id"])
    return {"items": items, "total": total, "page": page, "size": size}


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


def _oil_ingredients(db: Session, product_id: int, ingredients_raw: str | None) -> dict[str, list[str]] | None:
    """v2.4 오일류 4줄 (J-6): 종류별 전성분 원문 이름, 원문 순서. 전성분이 없으면 None."""
    if not ingredients_raw:
        return None
    result: dict[str, list[str]] = {t: [] for t in OIL_TYPES}
    for row in repository.select_oil_ingredients(db, product_id):
        result[row["oil_type"]].append(row["raw_ingredient_name"])
    return result


# 12-14 J 트랙 B 효능 태그 근거 통합표(data/raw/2026-12-14_track_b_evidence_full.xlsx) verified 20건의 원문 논문 링크 (J-8, planning/06 질문 3)
TRACK_B_PAPER_URLS: dict[tuple[int, str], str] = {
    (6, "GT01"): "https://pubmed.ncbi.nlm.nih.gov/23467280/",
    (8, "GT01"): "https://pubmed.ncbi.nlm.nih.gov/28503966/",
    (21, "GT01"): "https://pubmed.ncbi.nlm.nih.gov/38829483/",
    (26, "GT01"): "https://pubmed.ncbi.nlm.nih.gov/36200921/",
    (47, "GT01"): "https://pubmed.ncbi.nlm.nih.gov/38829483/",
    (118, "GT01"): "https://pubmed.ncbi.nlm.nih.gov/35038127/",
    (8, "GT02"): "https://pubmed.ncbi.nlm.nih.gov/28503966/",
    (22, "GT02"): "https://pubmed.ncbi.nlm.nih.gov/12553851/",
    (51, "GT02"): "https://pubmed.ncbi.nlm.nih.gov/17872588/",
    (56, "GT02"): "https://pubmed.ncbi.nlm.nih.gov/22995032/",
    (171, "GT02"): "https://pubmed.ncbi.nlm.nih.gov/29280987/",
    (28, "GT03"): "https://pubmed.ncbi.nlm.nih.gov/24399761/",
    (35, "GT03"): "https://pubmed.ncbi.nlm.nih.gov/36756687/",
    (48, "GT03"): "https://pubmed.ncbi.nlm.nih.gov/36756687/",
    (188, "GT03"): "https://pubmed.ncbi.nlm.nih.gov/19882025/",
    (60, "GT04"): "https://pubmed.ncbi.nlm.nih.gov/28036057/",
    (65, "GT05"): "https://pubmed.ncbi.nlm.nih.gov/15002656/",
    (87, "GT05"): "https://pubmed.ncbi.nlm.nih.gov/26347269/",
    (184, "GT05"): "https://pubmed.ncbi.nlm.nih.gov/8784274/",
    (342, "GT05"): "https://pubmed.ncbi.nlm.nih.gov/19695482/",
}

# 성분 표준명 기준 대체 매핑 (테스트 fixture 등 ID가 다를 때 보조)
TRACK_B_NAME_PAPER_URLS: dict[tuple[str, str], str] = {
    ("소듐하이알루로네이트", "GT01"): "https://pubmed.ncbi.nlm.nih.gov/23467280/",
    ("판테놀", "GT01"): "https://pubmed.ncbi.nlm.nih.gov/28503966/",
    ("하이드롤라이즈드하이알루로닉애씨드", "GT01"): "https://pubmed.ncbi.nlm.nih.gov/38829483/",
    ("하이알루로닉애씨드", "GT01"): "https://pubmed.ncbi.nlm.nih.gov/36200921/",
    ("하이드롤라이즈드소듐하이알루로네이트", "GT01"): "https://pubmed.ncbi.nlm.nih.gov/38829483/",
    ("엑토인", "GT01"): "https://pubmed.ncbi.nlm.nih.gov/35038127/",
    ("판테놀", "GT02"): "https://pubmed.ncbi.nlm.nih.gov/28503966/",
    ("세라마이드엔피", "GT02"): "https://pubmed.ncbi.nlm.nih.gov/12553851/",
    ("콜레스테롤", "GT02"): "https://pubmed.ncbi.nlm.nih.gov/17872588/",
    ("해바라기씨오일", "GT02"): "https://pubmed.ncbi.nlm.nih.gov/22995032/",
    ("돌콩오일", "GT02"): "https://pubmed.ncbi.nlm.nih.gov/29280987/",
    ("병풀추출물", "GT03"): "https://pubmed.ncbi.nlm.nih.gov/24399761/",
    ("마데카소사이드", "GT03"): "https://pubmed.ncbi.nlm.nih.gov/36756687/",
    ("아시아티코사이드", "GT03"): "https://pubmed.ncbi.nlm.nih.gov/36756687/",
    ("알로에베라잎추출물", "GT03"): "https://pubmed.ncbi.nlm.nih.gov/19882025/",
    ("녹차추출물", "GT04"): "https://pubmed.ncbi.nlm.nih.gov/28036057/",
    ("글루코노락톤", "GT05"): "https://pubmed.ncbi.nlm.nih.gov/15002656/",
    ("살리실릭애씨드", "GT05"): "https://pubmed.ncbi.nlm.nih.gov/26347269/",
    ("락틱애씨드", "GT05"): "https://pubmed.ncbi.nlm.nih.gov/8784274/",
    ("글라이콜릭애씨드", "GT05"): "https://pubmed.ncbi.nlm.nih.gov/19695482/",
}


def _resolve_paper_url(
    ingredient_id: int | None, standard_name: str | None, function_id: str, evidence_summary: str | None
) -> str | None:
    if ingredient_id and (ingredient_id, function_id) in TRACK_B_PAPER_URLS:
        return TRACK_B_PAPER_URLS[(ingredient_id, function_id)]
    if standard_name and (standard_name, function_id) in TRACK_B_NAME_PAPER_URLS:
        return TRACK_B_NAME_PAPER_URLS[(standard_name, function_id)]
    if evidence_summary:
        m = re.search(r"PMID\s*(\d+)", evidence_summary)
        if m:
            return f"https://pubmed.ncbi.nlm.nih.gov/{m.group(1)}/"
    return None


def _general_tags(db: Session, product_id: int, ingredients_raw: str | None) -> list[dict] | None:
    """v3.0 태그 B (원료적 효능, MVP M11, planning/06 v0.3): 검토 끝난(`verified`) 성분-태그만.

    태그마다 그 태그가 붙은 성분의 전성분 원문 이름, 원문 순서, 근거 요약, 논문 링크. 전성분이 없으면 None.
    "이 성분에 연구가 있다"는 정보이고 제품 효과가 아니다 (공통규칙 1.4). 루틴 분석에서는 세지 않는다 (planning/06 #2).
    """
    if not ingredients_raw:
        return None
    tags: dict[str, dict] = {}
    for row in repository.select_general_tags(db, product_id):
        tag = tags.setdefault(
            row["function_id"],
            {
                "function_id": row["function_id"],
                "function_name": row["function_name"],
                "ingredient_names": [],
                "ingredients": [],
            },
        )
        if row["raw_ingredient_name"] not in tag["ingredient_names"]:
            tag["ingredient_names"].append(row["raw_ingredient_name"])
            tag["ingredients"].append(
                {
                    "ingredient_id": row.get("ingredient_id"),
                    "raw_ingredient_name": row["raw_ingredient_name"],
                    "evidence_summary": row.get("evidence_summary"),
                    "source_url": _resolve_paper_url(
                        row.get("ingredient_id"),
                        row.get("standard_name"),
                        row["function_id"],
                        row.get("evidence_summary"),
                    ),
                }
            )
    return list(tags.values())


def _mark_functional(ingredients: list[dict]) -> list[dict]:
    """성분마다 기능성 고시 성분인지 표시 (is_functional_ingredient). 미연결 성분은 false."""
    return [
        {**i, "is_functional_ingredient": i["ingredient_id"] is not None and i["standard_name"] in FUNCTIONAL_INGREDIENT_NAMES}
        for i in ingredients
    ]


def _ingredients(db: Session, product_id: int, ingredients_raw: str | None) -> list[dict]:
    """성분 목록. 제품-성분 연결이 있으면 그대로, 없으면 원문을 나눠서 모두 unconfirmed로 (빼지 않음)."""
    rows = repository.select_ingredients(db, product_id)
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


def _functional_tags(db: Session, product_id: int, check_status: str) -> list[dict]:
    """트랙 A 태그. registered일 때만 채우고, 인정 성분은 가나다순 (API 명세서 3-3)."""
    if check_status != "registered":
        return []
    tags = []
    for row in repository.select_functional_claims(db, product_id):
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


def get_product_facts(db: Session, product_id: int) -> dict:
    """4-2 ProductFacts (API 명세서 3-3). 없는 제품이면 PRODUCT_NOT_FOUND."""
    row = repository.select_product(db, product_id)
    if row is None:
        raise AppError("PRODUCT_NOT_FOUND")
    raw = row["ingredients_raw"] or None
    summary_keys = ("product_id", "product_name", "brand", "category", "volume", "image_url", "verification_status")
    source = repository.select_source(db, row["source_id"])
    ingredients = _mark_functional(_ingredients(db, product_id, raw)) if raw else []
    fragrance, fragrance_names = fragrance_info(ingredients, raw)
    return {
        "product": {k: row[k] for k in summary_keys},
        "product_version": row["product_version"],
        "ingredients_raw": raw,
        "ingredients": ingredients,
        "functional_check_status": row["functional_check_status"],
        "functional_checked_at": row["functional_checked_at"],
        "functional_tags": _functional_tags(db, product_id, row["functional_check_status"]),
        "allergens": repository.select_allergens(db, product_id) if raw else [],
        "fragrance_status": fragrance,
        "fragrance_names": fragrance_names,
        "oil_ingredients": _oil_ingredients(db, product_id, raw),
        "general_tags": _general_tags(db, product_id, raw),  # v3.0 태그 B (verified만, M11)
        "source": {"source_url": source["source_url"], "accessed_at": source["accessed_at"]} if source else None,
    }

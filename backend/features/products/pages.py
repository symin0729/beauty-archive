"""products 기능의 화면 주소 (공통규칙 3.2, API 명세서 5장, 화면설계서 8-6·8-9·8-11).

- `GET /home`                  홈 (S-00-H): 검색창·카테고리·등록된 제품 둘러보기 (H-6)
- `GET /products/{product_id}` 제품 상세 (S-01-2): 4-2 ProductFacts를 그대로 보여 줌 (H-6)

`GET /search` 하나를 네 곳에서 쓴다. `purpose`에 따라 결과 카드의 버튼만 바뀐다.
- `explore` 홈에서 하는 일반 제품 탐색: 화장대에 추가·비교 담기 (H-6). 검색어가 성분 이름과 맞으면 성분도 함께 (S9)
- `vanity`  화장대에 추가 (S-01-1)
- `compare` 제품 간 비교 담기 (S-03). 기준·담은 제품은 주소 값으로 들고 다닌다. `purpose`가 없으면 이것
- `replace` 바꿔 넣을 새 제품 고르기 (S-02-1, Should). `category`로 결과를 거른다
"""

import calendar
from datetime import datetime
from urllib.parse import parse_qs, quote, urlencode, urlsplit

from fastapi import APIRouter, Depends, Form, Query, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.orm import Session

from backend.common.auth import require_user_id
from backend.common.db import get_db
from backend.config import CATEGORY_LABELS
from backend.common.templates import render
from backend.common.clock import now_iso
from backend.features.ingredients import service as ingredients_service
from backend.features.products import service
from backend.features.vanity import service as vanity_service

router = APIRouter(include_in_schema=False)

SEARCH_TEMPLATE = "features/products/search.html"
EXPLORE_TEMPLATE = "features/products/explore.html"
CATEGORIES_TEMPLATE = "features/products/categories.html"
HOME_TEMPLATE = "features/home/home.html"
DETAIL_TEMPLATE = "features/products/detail.html"
REQUEST_TEMPLATE = "features/products/request.html"
REQUEST_COMPLETE_TEMPLATE = "features/products/request_complete.html"
PURPOSES = ("vanity", "replace", "compare", "explore")
HOME_INGREDIENT_SIZE = 4  # 홈 검색 결과 위에 보여 주는 성분 수 (S9)
HOME_PRODUCT_INGREDIENT_LIMIT = 10  # 홈 검색 제품 결과에 쓰는 성분 수 (많은 제품에 든 순서, 12-14 실제 DB로 정함)
COMPARE_MAX = 3  # 기준 포함 최대 3개 (화면설계서 8-9)


def _is_safe_internal_url(url: str | None) -> bool:
    """오픈 리다이렉트 방지: 내부 상대 경로(/로 시작하고 //나 /\\로 시작하지 않는 경로)만 허용."""
    if not url:
        return False
    return url.startswith("/") and not url.startswith("//") and not url.startswith("/\\")


def _url(params: dict) -> str:
    """/search 주소 만들기. 빈 값은 빼고, 목록은 같은 이름을 여러 번 (예: product_ids=1&product_ids=2)."""
    clean = {k: v for k, v in params.items() if v not in (None, "", [])}
    return "/search?" + urlencode(clean, doseq=True)


@router.get("/home")
def home_page(
    request: Request,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    """S-00-H 홈.
    
    화장대 상태에 따른 2가지 화면 흐름:
    1. 화장대가 비어 있을 때 (has_products=False):
       - 제품 비교 카드 + 제품 등록하기 + 오늘의 다이어리 안내
    2. 제품이 등록되어 있을 때 (has_products=True):
       - 제품 비교 카드 + 메인 루틴 기능성 밸런스 요약 + 오늘의 다이어리
    """
    vanity_data = vanity_service.get_vanity(db, user_id)
    vanity_count = vanity_data.get("vanity_count", 0)
    has_products = vanity_count > 0

    # 메인 루틴 추출 및 채워진 단계 계산
    routines = vanity_data.get("routines", [])
    main_routine = next((r for r in routines if r.get("routine_type") in ("day", "main")), None)
    
    active_steps = []
    functional_tags_summary = []
    functional_balance = {
        "whitening": {"label": "미백", "count": 0, "pct": 0},
        "wrinkle": {"label": "주름", "count": 0, "pct": 0},
        "uv": {"label": "자외선", "count": 0, "pct": 0},
        "acne": {"label": "여드름", "count": 0, "pct": 0},
        "barrier": {"label": "장벽", "count": 0, "pct": 0},
    }
    overlap_count = 0
    overlap_ingredients_str = "제품 2개 이상 시 분석"
    allergen_detected_count = 0
    allergen_names_sample = []
    allergen_status_main = "표기된 고시 성분 없음"
    allergen_status_sub = "고시 알레르기 유발 성분 표기 없음"

    if has_products:
        from backend.features.products import service as prod_svc
        from backend.features.analysis import functional as func_mod

        active_steps = []
        step_pids = []
        if main_routine:
            for s in main_routine.get("steps", []):
                prods = s.get("products") or ([s["product"]] if s.get("product") else [])
                if prods:
                    active_steps.append(s)
                    for p in prods:
                        if p and p.get("product_id"):
                            step_pids.append(p["product_id"])
        tag_set = set()
        target_pids = step_pids if step_pids else vanity_service.product_ids(db, user_id)

        # 각 제품의 실제 상세 팩트(식약처 기능성 고시 태그 및 전성분) 조회
        facts = prod_svc.get_product_facts_many(db, target_pids)

        for fact in facts:
            # 1. 기능성 태그 기반 축 매핑 (미백, 주름, 자외선차단, 여드름 완화)
            prod_tags = fact.get("functional_tags", [])
            has_whitening = False
            has_wrinkle = False
            has_uv = False
            has_acne = False
            has_barrier = False

            for t in prod_tags:
                fname = t.get("function_name", "")
                tag_set.add(fname)
                if t.get("function_id") == "FT01":
                    has_whitening = True
                if t.get("function_id") == "FT02":
                    has_wrinkle = True
                if t.get("function_id") == "FT03":
                    has_uv = True
                if t.get("function_id") == "FT04":
                    has_acne = True
                if t.get("function_id") == "FT05":
                    has_barrier = True

            # 루틴 카드도 제품 사실 정보의 향료 확인 상태를 그대로 사용해요.
            for step in active_steps:
                for card in step.get("products") or [step.get("product")]:
                    if card and card["product_id"] == fact["product"]["product_id"]:
                        card["fragrance_status"] = fact.get("fragrance_status", "unknown")

            if has_whitening:
                functional_balance["whitening"]["count"] += 1
            if has_wrinkle:
                functional_balance["wrinkle"]["count"] += 1
            if has_uv:
                functional_balance["uv"]["count"] += 1
            if has_acne:
                functional_balance["acne"]["count"] += 1
            if has_barrier:
                functional_balance["barrier"]["count"] += 1

        functional_tags_summary = sorted(tag_set)
        total_p = max(len(step_pids) if step_pids else vanity_count, len(target_pids), 1)
        for k in functional_balance:
            c = functional_balance[k]["count"]
            # 제품에 등록된 트랙 A 기능성만 세고 전성분으로 추정하지 않아요.
            functional_balance[k]["pct"] = min(int((c / total_p) * 100), 100) if c > 0 else 0

        # 실제 기능성 중복(조합) 분석 연동
        overlap_target_facts = facts
        if len(overlap_target_facts) < 2 and vanity_count >= 2:
            vanity_pids = vanity_service.product_ids(db, user_id)
            if len(vanity_pids) >= 2:
                overlap_target_facts = prod_svc.get_product_facts_many(db, vanity_pids)

        if len(overlap_target_facts) >= 2:
            overlap_res = func_mod.functional_overlap(overlap_target_facts)
            overlap_tags = overlap_res.get("tags", [])
            overlap_ings = overlap_res.get("ingredients", [])
            overlap_count = len(overlap_tags) + len(overlap_ings)
            if overlap_count > 0:
                overlap_names = [t["function_name"] for t in overlap_tags] + [i["standard_name"] for i in overlap_ings]
                overlap_ingredients_str = ", ".join(overlap_names[:3])
            else:
                overlap_ingredients_str = "겹치는 주요 성분이 없어요"
        else:
            overlap_count = 0
            overlap_ingredients_str = "제품 2개 이상 시 분석"

        # 실제 알레르기 유발 고시 성분 표기 연동 및 전성분 제공 상태 구분
        products_with_ingredients = 0
        products_missing_ingredients = 0
        if step_pids:
            found_allergens = set()
            for fact in facts:
                raw_ing = fact.get("ingredients_raw")
                if raw_ing and raw_ing.strip():
                    products_with_ingredients += 1
                    p_allergens = fact.get("allergens") or []
                    if p_allergens:
                        allergen_detected_count += 1
                        for a in p_allergens:
                            if a.get("allergen_name"):
                                found_allergens.add(a.get("allergen_name"))
                else:
                    products_missing_ingredients += 1

            allergen_names_sample = sorted(found_allergens)

            if allergen_detected_count > 0:
                allergen_status_main = f"{allergen_detected_count}개 제품 표기"
                sample_str = " · ".join(allergen_names_sample[:3])
                if products_missing_ingredients > 0:
                    allergen_status_sub = f"{sample_str} (전성분 미제공 제품 포함)"
                else:
                    allergen_status_sub = sample_str
            else:
                if len(facts) > 0 and products_with_ingredients == 0:
                    allergen_status_main = "전성분 정보 없음"
                    allergen_status_sub = "전성분 미제공"
                elif products_missing_ingredients > 0:
                    allergen_status_main = "전성분 미제공 제품 포함"
                    allergen_status_sub = "일부 제품 전성분 미제공"
                else:
                    allergen_status_main = "표기된 고시 성분 없음"
                    allergen_status_sub = "고시 알레르기 유발 성분 표기 없음"

    if not main_routine and vanity_count >= 2:
        from backend.features.products import service as prod_svc
        from backend.features.analysis import functional as func_mod
        vanity_pids = vanity_service.product_ids(db, user_id)
        if len(vanity_pids) >= 2:
            overlap_target_facts = prod_svc.get_product_facts_many(db, vanity_pids)
            overlap_res = func_mod.functional_overlap(overlap_target_facts)
            overlap_tags = overlap_res.get("tags", [])
            overlap_ings = overlap_res.get("ingredients", [])
            overlap_count = len(overlap_tags) + len(overlap_ings)
            if overlap_count > 0:
                overlap_names = [t["function_name"] for t in overlap_tags] + [i["standard_name"] for i in overlap_ings]
                overlap_ingredients_str = ", ".join(overlap_names[:3])
            else:
                overlap_ingredients_str = "겹치는 주요 성분이 없어요"

    import calendar
    now_dt = datetime.fromisoformat(now_iso())
    cal_year = now_dt.year
    cal_month = now_dt.month
    cal_today = now_dt.day
    # 월 달력 매트릭스 (0은 빈 칸)
    month_weeks = calendar.monthcalendar(cal_year, cal_month)

    calendar_data = {
        "year": cal_year,
        "month": cal_month,
        "today": cal_today,
        "weeks": month_weeks,
    }

    today_str = now_iso()[:10]  # YYYY-MM-DD
    # 향후 다이어리 기능 확장을 고려한 기본 상태 객체
    today_diary = {
        "date": today_str,
        "is_recorded": False,
        "entry": None,
    }

    return render(request, HOME_TEMPLATE, {
        "has_products": has_products,
        "vanity_count": vanity_count,
        "main_routine": main_routine,
        "active_steps": active_steps,
        "functional_tags_summary": functional_tags_summary,
        "functional_balance": functional_balance,
        "overlap_count": overlap_count,
        "overlap_ingredients_str": overlap_ingredients_str,
        "allergen_detected_count": allergen_detected_count,
        "allergen_names_sample": allergen_names_sample,
        "allergen_status_main": allergen_status_main,
        "allergen_status_sub": allergen_status_sub,
        "today_diary": today_diary,
        "calendar_data": calendar_data,
    })


@router.get("/explore")
def explore_page(
    request: Request,
    category: str | None = None,
    sort: str = "default",
    functional: str | None = None,
    allergen_free: bool = False,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    """2.2 탐색 탭 메인 화면: 성분 아카이브 + 제품 둘러보기 및 전용 검색 페이지 이동 트리거."""
    valid_categories = set(CATEGORY_LABELS.keys()) | {"skincare"}
    category = category if category in valid_categories else None
    return render(request, EXPLORE_TEMPLATE, {
        "vanity_product_ids": vanity_service.product_ids(db, user_id),
        "CATEGORY_LABELS": CATEGORY_LABELS,
        "category": category,
        "sort": sort,
        "functional": functional,
        "allergen_free": allergen_free,
    })


@router.get("/categories")
@router.get("/explore/categories")
def categories_page(
    request: Request,
    tab: str = "category",
    category: str | None = None,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    """카테고리 탐색 화면 (S-00-CAT).
    
    서브탭:
    1. category (카테고리): 실제 DB 카테고리 5종 (클렌저, 토너, 앰플, 로션/크림, 선케어) 2단 레이아웃
    2. brand (브랜드): 실제 DB 브랜드 목록 (인기순)
    3. ingredient (성분별): 주요 기능성/인기 성분 목록
    4. wishlist (저장): localStorage 기반 저장한 제품
    5. recent (최근 본): localStorage 기반 최근 본 제품
    """
    from sqlalchemy import text
    
    # 1. DB 카테고리별 제품 수
    cat_counts_raw = db.execute(
        text("SELECT category, COUNT(*) FROM product GROUP BY category")
    ).fetchall()
    product_category_counts = {r[0]: r[1] for r in cat_counts_raw}

    # 2. 내 화장대 보유 현황 (회원 DB)
    vanity_data = vanity_service.get_vanity(db, user_id)
    owned_items = vanity_data.get("owned_items", [])
    
    vanity_cat_counts = {
        "cleanser": 0,
        "toner": 0,
        "ampoule": 0,
        "lotion/cream": 0,
        "suncare": 0,
    }
    vanity_brand_counts: dict[str, int] = {}
    for item in owned_items:
        p = item.get("product") or {}
        cat = p.get("category")
        if cat in vanity_cat_counts:
            vanity_cat_counts[cat] += 1
        brand = p.get("brand")
        if brand:
            vanity_brand_counts[brand] = vanity_brand_counts.get(brand, 0) + 1

    # 대분류 그룹별 보유 합계
    vanity_group_counts = {
        "skincare": vanity_cat_counts["toner"] + vanity_cat_counts["ampoule"] + vanity_cat_counts["lotion/cream"],
        "cleansing": vanity_cat_counts["cleanser"],
        "suncare": vanity_cat_counts["suncare"],
        "all": len(owned_items),
    }

    # 카테고리 대분류 및 세부분류 정의
    category_groups = [
        {
            "id": "skincare",
            "name": "스킨케어",
            "total_count": (product_category_counts.get("toner", 0) + product_category_counts.get("ampoule", 0) + product_category_counts.get("lotion/cream", 0)),
            "owned_count": vanity_group_counts["skincare"],
            "vanity_filter_url": "/vanity?tab=owned&category=skincare",
            "subcategories": [
                {
                    "code": "skincare",
                    "name": "스킨케어 전체",
                    "filter_url": "/explore?category=skincare",
                    "count": (product_category_counts.get("toner", 0) + product_category_counts.get("ampoule", 0) + product_category_counts.get("lotion/cream", 0)),
                    "owned_count": vanity_group_counts["skincare"],
                },
                {
                    "code": "toner",
                    "name": "토너·패드",
                    "filter_url": "/explore?category=toner",
                    "count": product_category_counts.get("toner", 0),
                    "owned_count": vanity_cat_counts.get("toner", 0),
                },
                {
                    "code": "ampoule",
                    "name": "에센스·세럼·앰플",
                    "filter_url": "/explore?category=ampoule",
                    "count": product_category_counts.get("ampoule", 0),
                    "owned_count": vanity_cat_counts.get("ampoule", 0),
                },
                {
                    "code": "lotion/cream",
                    "name": "로션·크림",
                    "filter_url": "/explore?category=lotion/cream",
                    "count": product_category_counts.get("lotion/cream", 0),
                    "owned_count": vanity_cat_counts.get("lotion/cream", 0),
                },
            ],
        },
        {
            "id": "cleansing",
            "name": "클렌징",
            "total_count": product_category_counts.get("cleanser", 0),
            "owned_count": vanity_group_counts["cleansing"],
            "vanity_filter_url": "/vanity?tab=owned&category=cleanser",
            "subcategories": [
                {
                    "code": "cleanser",
                    "name": "클렌징 전체",
                    "filter_url": "/explore?category=cleanser",
                    "count": product_category_counts.get("cleanser", 0),
                    "owned_count": vanity_cat_counts.get("cleanser", 0),
                },
                {
                    "code": "cleanser",
                    "name": "클렌저·폼·오일",
                    "filter_url": "/explore?category=cleanser",
                    "count": product_category_counts.get("cleanser", 0),
                    "owned_count": vanity_cat_counts.get("cleanser", 0),
                },
            ],
        },
        {
            "id": "suncare",
            "name": "선케어",
            "total_count": product_category_counts.get("suncare", 0),
            "owned_count": vanity_group_counts["suncare"],
            "vanity_filter_url": "/vanity?tab=owned&category=suncare",
            "subcategories": [
                {
                    "code": "suncare",
                    "name": "선케어 전체",
                    "filter_url": "/explore?category=suncare",
                    "count": product_category_counts.get("suncare", 0),
                    "owned_count": vanity_cat_counts.get("suncare", 0),
                },
                {
                    "code": "suncare",
                    "name": "선크림·선스틱·선로션",
                    "filter_url": "/explore?category=suncare",
                    "count": product_category_counts.get("suncare", 0),
                    "owned_count": vanity_cat_counts.get("suncare", 0),
                },
            ],
        },
        {
            "id": "all",
            "name": "전체 보기",
            "total_count": sum(product_category_counts.values()),
            "owned_count": vanity_group_counts["all"],
            "vanity_filter_url": "/vanity?tab=owned",
            "subcategories": [
                {
                    "code": "",
                    "name": "전체 제품",
                    "filter_url": "/explore",
                    "count": sum(product_category_counts.values()),
                    "owned_count": vanity_group_counts["all"],
                },
                {
                    "code": "cleanser",
                    "name": "클렌저",
                    "filter_url": "/explore?category=cleanser",
                    "count": product_category_counts.get("cleanser", 0),
                    "owned_count": vanity_cat_counts.get("cleanser", 0),
                },
                {
                    "code": "toner",
                    "name": "토너",
                    "filter_url": "/explore?category=toner",
                    "count": product_category_counts.get("toner", 0),
                    "owned_count": vanity_cat_counts.get("toner", 0),
                },
                {
                    "code": "ampoule",
                    "name": "앰플",
                    "filter_url": "/explore?category=ampoule",
                    "count": product_category_counts.get("ampoule", 0),
                    "owned_count": vanity_cat_counts.get("ampoule", 0),
                },
                {
                    "code": "lotion/cream",
                    "name": "로션/크림",
                    "filter_url": "/explore?category=lotion/cream",
                    "count": product_category_counts.get("lotion/cream", 0),
                    "owned_count": vanity_cat_counts.get("lotion/cream", 0),
                },
                {
                    "code": "suncare",
                    "name": "선케어",
                    "filter_url": "/explore?category=suncare",
                    "count": product_category_counts.get("suncare", 0),
                    "owned_count": vanity_cat_counts.get("suncare", 0),
                },
            ],
        },
    ]

    # 3. 브랜드 목록 (상위 인기 브랜드)
    brands_raw = db.execute(
        text("SELECT brand, COUNT(*) as cnt FROM product GROUP BY brand ORDER BY cnt DESC, brand ASC LIMIT 60")
    ).fetchall()
    brands_list = [
        {
            "brand": r[0],
            "count": r[1],
            "owned_count": vanity_brand_counts.get(r[0], 0),
            "search_url": f"/search?purpose=explore&q={quote(r[0])}",
        }
        for r in brands_raw
    ]

    # 4. 인기/기능성 주요 성분 목록
    ingredients_raw = db.execute(
        text("""
            SELECT i.ingredient_id, i.standard_name, COUNT(pi.product_id) as cnt
            FROM ingredient i
            JOIN product_ingredient pi ON i.ingredient_id = pi.ingredient_id
            GROUP BY i.ingredient_id, i.standard_name
            ORDER BY cnt DESC
            LIMIT 40
        """)
    ).fetchall()
    
    key_ingredients = [
        {"id": r[0], "name": r[1], "count": r[2], "url": f"/ingredients/{r[0]}"}
        for r in ingredients_raw
    ]

    # 5. 기능성 태그 목록 (미백, 주름개선, 자외선차단 등)
    functional_chips = [
        {"code": "FT01", "name": "미백 기능성", "url": "/explore?functional=FT01"},
        {"code": "FT02", "name": "주름개선 기능성", "url": "/explore?functional=FT02"},
        {"code": "FT03", "name": "자외선차단 기능성", "url": "/explore?functional=FT03"},
        {"code": "allergen_free", "name": "알레르기 표기 없음", "url": "/explore?allergen_free=1"},
    ]

    return render(request, CATEGORIES_TEMPLATE, {
        "active_subtab": tab if tab in ("category", "brand", "ingredient", "wishlist", "recent") else "category",
        "selected_category": category or "",
        "category_groups": category_groups,
        "brands_list": brands_list,
        "key_ingredients": key_ingredients,
        "functional_chips": functional_chips,
        "vanity_cat_counts": vanity_cat_counts,
        "vanity_product_ids": vanity_service.product_ids(db, user_id),
    })


@router.get("/products/request")
def product_registration_request_page(
    request: Request,
    q: str | None = None,
    category: str | None = None,
    back_url: str | None = None,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    """Screen 2: 제품 등록 요청 폼 화면."""
    safe_back_url = back_url if _is_safe_internal_url(back_url) else "/search?purpose=explore"
    valid_category = category if category in CATEGORY_LABELS else ""
    categories = [{"value": k, "label": v} for k, v in CATEGORY_LABELS.items()]

    initial_product_name = q.strip() if q else ""
    initial_brand = ""

    context = {
        "categories": categories,
        "initial_brand": initial_brand,
        "initial_product_name": initial_product_name,
        "initial_category": valid_category,
        "back_url": safe_back_url,
    }
    return render(request, REQUEST_TEMPLATE, context)


@router.post("/products/request")
def product_registration_request_submit_page(
    request: Request,
    brand: str = Form(...),
    product_name: str = Form(...),
    category: str = Form(...),
    product_url: str | None = Form(None),
    comment: str | None = Form(None),
    back_url: str | None = Form(None),
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    """HTML 폼 POST 제출 지원 (JavaScript 비활성 또는 fallback용)."""
    safe_back_url = back_url if _is_safe_internal_url(back_url) else "/search?purpose=explore"
    req = service.submit_registration_request(
        db,
        user_id=user_id,
        brand=brand,
        product_name=product_name,
        category=category,
        product_url=product_url,
        comment=comment,
    )
    complete_url = f"/products/request/complete?request_id={req['request_id']}&back_url={quote(safe_back_url, safe='')}"
    return RedirectResponse(complete_url, status_code=303)


@router.get("/products/request/complete")
def product_registration_complete_page(
    request: Request,
    request_id: int | None = None,
    brand: str | None = None,
    product_name: str | None = None,
    category: str | None = None,
    back_url: str | None = None,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    """Screen 3: 제품 등록 요청 완료 화면."""
    req_data = None
    if request_id:
        try:
            req = service.get_registration_request(db, request_id, user_id=user_id)
            if req:
                req_data = {
                    "brand": req["brand"],
                    "product_name": req["product_name"],
                    "category": req["category"],
                    "category_label": CATEGORY_LABELS.get(req["category"], req["category"]),
                }
        except Exception:
            req_data = None

    if not req_data and brand and product_name and category:
        req_data = {
            "brand": brand,
            "product_name": product_name,
            "category": category,
            "category_label": CATEGORY_LABELS.get(category, category),
        }

    if not req_data:
        req_data = {
            "brand": "",
            "product_name": "",
            "category": "",
            "category_label": "",
        }

    safe_back_url = back_url if _is_safe_internal_url(back_url) else "/search?purpose=explore"
    context = {
        "request_data": req_data,
        "back_url": safe_back_url,
    }
    return render(request, REQUEST_COMPLETE_TEMPLATE, context)


@router.get("/products/{product_id}")
def product_detail_page(
    request: Request,
    product_id: int,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    """S-01-2 제품 상세. 없는 제품이면 PRODUCT_NOT_FOUND(404) 공통 안내 화면."""
    facts = service.get_product_facts(db, product_id)
    my_latest_usage_log = service.get_latest_usage_log(db, user_id, product_id)
    facts["my_latest_usage_log"] = my_latest_usage_log
    raw_back = request.query_params.get("back_url")
    from_param = request.query_params.get("from")
    if raw_back and _is_safe_internal_url(raw_back):
        back_url = raw_back
    elif from_param == "home":
        back_url = "/home"
    elif from_param == "explore":
        back_url = "/explore"
    elif from_param == "vanity":
        back_url = "/vanity"
    elif from_param == "analysis":
        back_url = "/analysis"
    elif from_param in ("profile", "me"):
        back_url = "/me"
    elif from_param == "ingredients":
        back_url = "/ingredients"
    elif from_param and _is_safe_internal_url(from_param):
        back_url = from_param
    else:
        back_url = "/search?purpose=explore"
    # 비교 검색에서 상세로 들어온 경우 기존 선택 순서와 기준 제품을 유지해요.
    compare_url = _url({"purpose": "compare", "base_product_id": product_id})
    previous = urlsplit(back_url)
    params = parse_qs(previous.query)
    if previous.path == "/search" and params.get("purpose", ["compare"])[0] == "compare":
        selected = []
        for value in params.get("base_product_id", [])[:1] + params.get("product_ids", []):
            if value.isdecimal() and int(value) > 0 and int(value) not in selected:
                selected.append(int(value))
        selected = selected[:COMPARE_MAX]
        if product_id not in selected and len(selected) < COMPARE_MAX:
            selected.append(product_id)
        keep = {key: params[key][0] for key in ("q", "category", "from", "ingredient_id") if params.get(key)}
        compare_url = _url({**keep, "purpose": "compare", "base_product_id": selected[0], "product_ids": selected[1:]})
    replacement_context = None
    if previous.path == "/search" and params.get("purpose") == ["replace"]:
        routine = params.get("routine_type", [None])[0]
        category = params.get("category", [None])[0]
        if routine in ("main", "sub1", "sub2", "day", "night") and category in CATEGORY_LABELS:
            replacement_context = {"routine_type": routine, "category": category}

    active_tab = "explore"
    if back_url.startswith("/vanity"):
        active_tab = "vanity"
    elif back_url.startswith("/home"):
        active_tab = "home"
    elif back_url.startswith(("/me", "/profile")):
        active_tab = "profile"
    elif back_url.startswith("/analysis"):
        active_tab = "analysis"

    return render(request, DETAIL_TEMPLATE, {
        "product": facts,  # 4-2 응답 그대로. 템플릿은 product.product(카드)·product.ingredients 등을 읽음
        "in_vanity": product_id in vanity_service.product_ids(db, user_id),
        "my_latest_usage_log": my_latest_usage_log,
        "back_url": back_url,
        "active_tab": active_tab,
        "compare_url": compare_url,
        "replacement_context": replacement_context,
    })


@router.get("/search")
def search_page(
    request: Request,
    q: str | None = None,
    purpose: str | None = None,
    page: int = Query(1, ge=1),
    category: str | None = None,
    sort: str = Query("default"),
    functional: str | None = Query(None),
    allergen_free: bool = Query(False),
    routine_type: str | None = None,
    base_product_id: int | None = None,
    product_ids: list[int] = Query([]),
    ingredient_id: int | None = None,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> Response:
    purpose = purpose if purpose in PURPOSES else "compare"
    q = (q or "").strip()
    category = category if category in CATEGORY_LABELS else None

    from_param = request.query_params.get("from")
    raw_back = request.query_params.get("back_url")
    if raw_back and _is_safe_internal_url(raw_back):
        back_url = raw_back
    elif from_param == "home":
        back_url = "/home"
    elif from_param == "explore":
        back_url = "/explore"
    elif from_param == "vanity":
        back_url = "/vanity"
    elif from_param == "analysis":
        routine = request.query_params.get("routine") or "main"
        back_url = f"/analysis?tab=routine&routine={routine}"
    elif from_param == "compare-builder":
        back_url = "/analysis?tab=compare"
    elif from_param in ("profile", "me"):
        back_url = "/me"
    elif from_param and _is_safe_internal_url(from_param):
        back_url = from_param
    elif purpose == "replace":
        back_url = f"/replace?routine_type={routine_type or 'main'}"
    elif purpose == "vanity":
        back_url = "/vanity"
    elif purpose == "compare":
        back_url = "/analysis?tab=compare" if from_param == "compare-builder" else "/analysis"
    else:
        back_url = "/home"

    # 비교 담기: 기준과 겹치거나 같은 번호 두 번, 칸 수를 넘는 것은 버린다
    picked: list[int] = []
    if purpose == "compare":
        for pid in product_ids:
            if pid != base_product_id and pid not in picked and len(picked) < COMPARE_MAX - 1:
                picked.append(pid)

    # 화장대 제품 검색 view 파라미터 확인 (view=all 시 전체 목록 표시)
    view = request.query_params.get("view")

    # 검색 전에는 전체 카탈로그를 나열하지 않는다. 화장대 목록과 검색 결과를 구분한다.
    # 홈 검색(explore)은 검색어로 찾은 성분이 든 제품도 함께 (S9): "히알루론산" → 소듐하이알루로네이트 든 제품
    # 특정 성분(ingredient_id)이 선택된 경우 해당 정규(canonical) 성분이 포함된 제품을 필터링/탐색
    if purpose == "explore" and ingredient_id:
        result = service.explore_products(
            db, q, [ingredient_id], category=category, page=page, require_ingredient_match=True,
            sort=sort, functional=functional, allergen_free=allergen_free
        )
    elif purpose == "explore" and q:
        ingredient_ids = ingredients_service.matching_ingredient_ids(db, q, HOME_PRODUCT_INGREDIENT_LIMIT)
        result = service.explore_products(
            db, q, ingredient_ids, category=category, page=page,
            sort=sort, functional=functional, allergen_free=allergen_free
        )
    elif q or category or functional or allergen_free or (purpose == "vanity" and view == "all"):
        result = service.search_products(
            db, q=q or None, category=category, page=page, size=service.DEFAULT_SIZE,
            sort=sort, functional=functional, allergen_free=allergen_free
        )
    else:
        result = {"items": [], "total": 0, "page": page, "size": service.DEFAULT_SIZE}
    keep = {
        "purpose": purpose,
        "q": q,
        "category": category,
        "sort": sort if sort != "default" else None,
        "functional": functional,
        "allergen_free": "1" if allergen_free else None,
        "routine_type": routine_type if purpose == "replace" else None,
    }
    if from_param:
        keep["from"] = from_param
    if raw_back and _is_safe_internal_url(raw_back):
        keep["back_url"] = raw_back
    if ingredient_id:
        keep["ingredient_id"] = ingredient_id
    if purpose == "vanity" and view == "all":
        keep["view"] = "all"
    compare_keep = {"base_product_id": base_product_id, "product_ids": picked} if purpose == "compare" else {}

    current_search_url = _url({**keep, **compare_keep, "page": page})

    context: dict = {
        **result,  # 4-1 응답 펼침: items, total, page, size
        "q": q,
        "purpose": purpose,
        "view": view,
        "back_url": back_url,
        "from_tab": from_param,
        "current_url": current_search_url,
        "has_more": page * result["size"] < result["total"],
        "next_page_url": _url({**keep, **compare_keep, "page": page + 1}),
        "vanity_product_ids": vanity_service.product_ids(db, user_id) if purpose in ("vanity", "explore") else [],
        "category": keep["category"],
        "sort": sort,
        "functional": functional,
        "allergen_free": allergen_free,
        "routine_type": keep["routine_type"],
        "ingredient_id": ingredient_id,
        "CATEGORY_LABELS": CATEGORY_LABELS,
    }

    # 홈 검색창에서 성분도 찾기 (S9, H-8): 검색어에 맞는 성분 몇 개 + 성분 검색 전체 보기 주소.
    # 성분을 누르면 /ingredients/{id}에서 그 성분이 든 제품 목록을 본다.
    ingredients = (
        ingredients_service.search_ingredients(db, q=q, page=1, size=HOME_INGREDIENT_SIZE)
        if purpose == "explore" and q else {"items": [], "total": 0}
    )
    context["ingredient_items"] = ingredients["items"]
    context["ingredient_total"] = ingredients["total"]
    context["ingredient_search_url"] = "/ingredients?" + urlencode({"q": q}) if ingredients["total"] else None

    # 성분 동의어/이명/INCI 검색 결과 칩 목록 (성분 검색 결과 접기/펼치기 및 선택 시 canonical 성분 제품 필터링 지원)
    synonym_chips = (
        ingredients_service.search_ingredient_synonyms(db, q=q, selected_ingredient_id=ingredient_id)
        if purpose == "explore" and q else []
    )
    context["synonym_chips"] = synonym_chips
    context["synonym_chips_count"] = len(synonym_chips)

    # S-02-1 ③: 무엇을 바꾸는 중인지 화면 위에 보여 준다 (고른 루틴·단계의 지금 제품)
    if purpose == "replace":
        routines = vanity_service.get_vanity(db, user_id)["routines"]
        norm_rt = vanity_service.normalize_routine_type(routine_type) if routine_type else None
        selected = next((r for r in routines if r["routine_type"] in (routine_type, norm_rt)), None)
        step = next((s for s in selected["steps"] if s["category"] == category), None) if selected else None
        context["current_product"] = step["product"] if step else None

    if purpose == "compare":
        base = service.get_summaries(db, [base_product_id]) if base_product_id else []
        context["base_product"] = base[0] if base else None
        context["compare_products"] = service.get_summaries(db, picked)
        can_add = context["base_product"] is not None and len(picked) < COMPARE_MAX - 1
        context["can_add"] = can_add
        context["compare_ready"] = context["base_product"] is not None and len(picked) >= 1
        # 카드 버튼 주소: 기준이 없으면 "기준으로 지정", 있으면 "비교에 담기" (이미 담은 제품은 없음)
        chosen = set(picked) | ({base_product_id} if base_product_id else set())
        actions = {}
        for item in result["items"]:
            pid = item["product_id"]
            if pid in chosen:
                continue
            if context["base_product"] is None:
                actions[pid] = _url({**keep, "base_product_id": pid, "product_ids": picked})
            elif can_add:
                actions[pid] = _url({**keep, "base_product_id": base_product_id, "product_ids": picked + [pid]})
        context["action_urls"] = actions
        # [빼기] 주소
        removes = {}
        if base_product_id:
            # A를 빼면 다음 제품을 기준으로 올려 나머지 선택을 유지해요.
            removes[base_product_id] = _url({
                **keep,
                "base_product_id": picked[0] if picked else None,
                "product_ids": picked[1:],
            })
        for pid in picked:
            removes[pid] = _url({**keep, "base_product_id": base_product_id, "product_ids": [p for p in picked if p != pid]})
        context["remove_urls"] = removes

    return render(request, SEARCH_TEMPLATE, context)

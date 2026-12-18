"""ingredients 기능의 규칙 (MVP 범위 S9 성분 조회, H-8, API 명세서 3-5·4-23·4-24).

이미 있는 데이터만 쓴다. 사실 정보만 보여 주고 좋다·나쁘다 판정은 하지 않는다 (공통규칙 1.4).
- 식약처 기능성 고시 성분인지: 비교 표 🟣 색칠과 같은 목록 (products.service.functional_ingredient_names, 식약처 데이터 기준)
- 알레르기 유발 성분인지: 고시 25종의 이름들(match_names)과 표준 이름이 같은지
- 오일류 종류와 KCIA 정의: ingredient_oil_type
- 이 성분이 들어 있는 등록 제품 수와 목록
EWG 등급은 쓰지 않는다(판정처럼 읽힘). 배합 목적·CAS 번호는 seed에 없어 넣지 않는다 (MVP 범위 S9).
"""

import csv
from pathlib import Path

from sqlalchemy.orm import Session

from backend.common.errors import AppError
from backend.features.ingredients import repository
from backend.features.products.service import functional_ingredient_names

DEFAULT_SIZE = 20
MAX_SIZE = 50
FEATURED_COUNT = 4  # 홈 "성분 아카이브" 카드에 넣는 성분 수 (H-8: 2~4건)

# 흔한 이름 짝 목록 (12-14, M): common_names.csv — 성분 2,751개마다 한 줄, "흔한_이름" 칸(| 구분, 없으면 빈칸).
# 성분 사전에는 "하이알루로닉애씨드"처럼 KCIA 전성분 표기만 있어 "히알루론산"·"구연산"으로는 안 찾아진다.
# 흔한 이름으로 검색하면 그 줄의 표준 이름으로도 찾는다 (표준 이름을 친 것과 같음: 이름에 그 말이 든 성분도 함께).
# 전성분 2,751개를 보고 AI가 후보를 만들고 자동 검사함. "확인" 칸은 M·J가 채움 (✅·❌, ❌ 줄은 쓰지 않음).
# 검색에만 쓰고 데이터·전성분 연결에는 쓰지 않는다. 낱말 전체가 흔한_이름과 같을 때만 (영문은 대소문자 무시).
# Step 2에서 J 데이터(ingredients.csv 일반명 칸)로 옮길 예정.
COMMON_NAMES_FILE = Path(__file__).with_name("common_names.csv")


def _load_common_names() -> dict[str, list[str]]:
    names: dict[str, list[str]] = {}
    with COMMON_NAMES_FILE.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["확인"].strip() == "❌":
                continue
            for common in row["흔한_이름"].split("|"):
                key = common.strip().lower()
                if key:
                    names.setdefault(key, []).append(row["표준_이름"].strip())
    return names


def _load_ingredient_synonyms_data() -> dict[int, dict]:
    """성분 번호별 표준 이름, 영문(INCI) 이름, 등록된 다른 표기(이명/별칭) 및 흔한 이름 맵."""
    data: dict[int, dict] = {}
    if not COMMON_NAMES_FILE.exists():
        return data
    with COMMON_NAMES_FILE.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["확인"].strip() == "❌":
                continue
            try:
                iid = int(row["성분_번호"])
            except (ValueError, TypeError):
                continue
            aliases = [a.strip() for a in (row.get("이미_있는_다른_표기") or "").split("|") if a.strip()]
            commons = [c.strip() for c in (row.get("흔한_이름") or "").split("|") if c.strip()]
            data[iid] = {
                "standard_name": (row.get("표준_이름") or "").strip(),
                "english_name": (row.get("영문_이름") or "").strip(),
                "aliases": aliases,
                "common_names": commons,
            }
    return data


COMMON_NAMES: dict[str, list[str]] = _load_common_names()
INGREDIENT_SYNONYMS_DATA: dict[int, dict] = _load_ingredient_synonyms_data()


# 자동 바꿈 규칙 (12-14, M): 짝 목록에 없어도 흔한 표기 차이를 KCIA 표준 표기로 바꿔 함께 찾는다.
# 1) 옛 표기·외래어 표기 차이. 예: 부틸렌글리콜 → 부틸렌글라이콜, 가수분해콜라겐 → 하이드롤라이즈드콜라겐
SPELLING_RULES: list[tuple[str, str]] = [
    ("히알루", "하이알루"),
    ("트리", "트라이"),
    ("디", "다이"),
    ("글리콜", "글라이콜"),
    ("부틸", "뷰틸"),
    ("에칠", "에틸"),
    ("메칠", "메틸"),
    ("메치콘", "메티콘"),  # 디메치콘 → 다이메티콘
    ("이소", "아이소"),  # 이소프로필 → 아이소프로필
    ("니아신", "나이아신"),
    ("시아노", "사이아노"),
    ("펩티드", "펩타이드"),
    ("가수분해", "하이드롤라이즈드"),
    ("수소첨가", "하이드로제네이티드"),
    ("로스", "로오스"),  # 셀룰로스·트레할로스 → 셀룰로오스·트레할로오스
    ("코스", "코오스"),  # 글루코스 → 글루코오스
    ("토스", "토오스"),  # 락토스 → 락토오스
    ("노스", "노오스"),  # 람노스·만노스 → 람노오스·만노오스
]
# 2) "○○산" → "○○익애씨드"·"○○릭애씨드"·"○○애씨드", 줄기 끝이 바뀌는 것은 아래 표대로.
#    예: 살리실산 → 살리실릭애씨드, 아스코르브산 → 아스코빅애씨드, 히알루론산 → 하이알루로닉애씨드
ACID_ENDINGS: list[tuple[str, str]] = [
    ("르브", "빅"),  # 아스코르브산 → 아스코빅애씨드
    ("르", "릭"),  # 스테아르산 → 스테아릭애씨드
    ("론", "로닉"),  # 히알루론산 → 하이알루로닉애씨드
    ("트", "틱"),  # 락트산·팔미트산 → 락틱·팔미틱애씨드
    ("빈", "빅"),  # 소르빈산 → 소르빅애씨드
    ("삼", "사믹"),  # 트라넥삼산 → 트라넥사믹애씨드
]
# 3) 기름: "○○유"(3글자 이상) → "○○오일"·"○○씨오일". 예: 올리브유 → 올리브오일, 해바라기유 → 해바라기씨오일
#    ("○○오일" → "○○씨오일"은 녹차오일·녹차씨오일처럼 다른 성분이 섞여 넣지 않음. 필요한 것은 짝 목록에)


def _variants(word: str) -> list[str]:
    """낱말 하나를 찾을 말들: 낱말 그대로 + 짝 목록 + 자동 바꿈 규칙. 결과만 넓어지고 줄지는 않는다.

    규칙은 표준 이름 2,751개를 그대로 검색했을 때 결과가 늘어나는 것이 0개인지 확인했다 (12-14).
    """
    found = [word, *COMMON_NAMES.get(word.lower(), [])]
    for old, new in SPELLING_RULES:
        found += [v.replace(old, new) for v in found if old in v]
    for v in list(found):
        if v.endswith("산") and len(v) >= 3:
            stem = v[:-1]
            found += [stem + "익애씨드", stem + "릭애씨드", stem + "애씨드"]
            found += [stem[: -len(end)] + new + "애씨드" for end, new in ACID_ENDINGS if stem.endswith(end)]
        if v.endswith("유") and len(v) >= 3:
            found += [v[:-1] + "오일", v[:-1] + "씨오일"]
    return list(dict.fromkeys(found))  # 순서 유지, 겹침 제거


def _word_groups(q: str | None) -> list[list[str]]:
    """검색어를 낱말로 나누고, 낱말마다 함께 찾을 말을 붙인다.

    띄어 쓴 검색어가 붙여 쓰면 짝 목록 이름이 되면 한 낱말로 본다. 예: "비타민 C" → "비타민C".
    """
    words = (q or "").split()
    joined = "".join(words)
    if len(words) > 1 and joined.lower() in COMMON_NAMES:
        words = [joined]
    return [_variants(word) for word in words]


def _allergen_names(db: Session) -> dict[str, str]:
    """전성분에 쓰이는 이름 → 고시 알레르기 성분 이름. 예: '시트로넬롤' → '시트로넬올'."""
    names: dict[str, str] = {}
    for row in repository.select_allergens(db):
        for name in (row["match_names"] or "").split("|"):
            if name.strip():
                names[name.strip()] = row["allergen_name"]
        names[row["allergen_name"]] = row["allergen_name"]
    return names


def ingredient_marks(db: Session) -> dict:
    """한 번의 화면 요청에서 공통 성분 표시 기준을 함께 사용해요."""
    return {"allergens": _allergen_names(db), "functional": functional_ingredient_names(db)}


def _with_marks(db: Session, cards: list[dict], marks: dict | None = None) -> list[dict]:
    """성분 카드마다 표시 3가지를 붙인다 (IngredientSummary)."""
    if not cards:
        return []
    marks = ingredient_marks(db) if marks is None else marks
    allergens, functional = marks["allergens"], marks["functional"]
    oils = repository.select_oil_types(db, [c["ingredient_id"] for c in cards])
    return [
        {
            **card,
            "is_functional_ingredient": card["standard_name"] in functional,
            "allergen_name": allergens.get(card["standard_name"]),
            "oil_type": oils[card["ingredient_id"]]["oil_type"] if card["ingredient_id"] in oils else None,
        }
        for card in cards
    ]


def search_ingredients(
    db: Session,
    q: str | None = None,
    category: str | None = None,
    page: int = 1,
    size: int = DEFAULT_SIZE,
    marks: dict | None = None,
) -> dict:
    """4-23. 검색어의 낱말이 모두 한글·영문 이름이나 다른 표기에 들어 있으면 찾는다.
    흔히 부르는 이름(COMMON_NAMES, 예: 히알루론산)과 흔한 표기 차이(SPELLING_RULES·ACID_ENDINGS,
    예: 살리실산 → 살리실릭애씨드, 부틸렌글리콜 → 부틸렌글라이콜)는 사전 이름으로도 찾는다.
    category: 'all' | 'functional' | 'allergen' | 'oil' 필터 지원.

    검색어가 없으면 전체 목록(많은 제품에 든 성분부터). 결과가 없어도 오류가 아니다.
    """
    marks = ingredient_marks(db) if marks is None else marks
    functional = sorted(marks["functional"]) if category == "functional" else None
    allergens = sorted(set(marks["allergens"].values())) if category == "allergen" else None
    cards, total = repository.search(
        db,
        _word_groups(q),
        size,
        (page - 1) * size,
        category=category,
        functional_names=functional,
        allergen_names=allergens,
    )
    return {"items": _with_marks(db, cards, marks), "total": total, "page": page, "size": size}


def matching_ingredient_ids(db: Session, q: str | None, limit: int) -> list[int]:
    """검색어로 찾은 성분 번호 (4-23과 같은 방식, 많은 제품에 든 성분부터 limit개). 홈 검색 제품 결과에 쓴다."""
    if not (q or "").split():
        return []
    cards, _ = repository.search(db, _word_groups(q), limit, 0)
    return [c["ingredient_id"] for c in cards]


def ingredient_groups(db: Session, marks: dict | None = None) -> dict:
    """검색 전 묶음은 동일한 표시 기준을 한 번만 읽어 사용해요."""
    marks = ingredient_marks(db) if marks is None else marks
    allergen_names = sorted(set(marks["allergens"].values()))
    return {
        "functional_ingredients": _with_marks(db, repository.select_cards_by_names(db, sorted(marks["functional"])), marks),
        "allergen_ingredients": _with_marks(db, repository.select_cards_by_names(db, allergen_names), marks),
        "oil_ingredients": _with_marks(db, repository.select_oil_ingredients(db), marks),
    }


def featured_ingredients(db: Session, count: int = FEATURED_COUNT) -> list[dict]:
    """홈 카드용: 기능성 고시 성분 중 등록 제품에 많이 든 순서로 몇 개. 제품에 없는 성분은 뺀다."""
    marks = ingredient_marks(db)
    cards = repository.select_cards_by_names(db, sorted(marks["functional"]))
    return _with_marks(db, [c for c in cards if c["product_count"] > 0][:count], marks)


def get_ingredient_detail(db: Session, ingredient_id: int, page: int = 1, size: int = DEFAULT_SIZE) -> dict:
    """4-24 IngredientDetail. 없는 성분이면 INGREDIENT_NOT_FOUND."""
    row = repository.select_ingredient(db, ingredient_id)
    if row is None:
        raise AppError("INGREDIENT_NOT_FOUND")
    products, total = repository.select_products(db, ingredient_id, size, (page - 1) * size)
    marked = _with_marks(db, [{**row, "product_count": total}])[0]
    oil = repository.select_oil_types(db, [ingredient_id]).get(ingredient_id)
    track_a = repository.select_track_a(db, marked["standard_name"])
    track_b = repository.select_track_b(db, ingredient_id)
    return {
        "ingredient": {
            "ingredient_id": marked["ingredient_id"],
            "standard_name": marked["standard_name"],
            "english_name": marked["english_name"] or None,
            "product_count": total,
            "is_functional_ingredient": marked["is_functional_ingredient"],
            "allergen_name": marked["allergen_name"],
            "oil_type": marked["oil_type"],
        },
        "aliases": [a.strip() for a in (row["aliases"] or "").split("|") if a.strip()],
        "cas_no": row.get("cas_no") or None,
        "kcia_definition": (oil or {}).get("kcia_definition") or None,
        "track_a": track_a,
        "track_b": track_b,
        "formulation_purposes": [],
        "products": products,
        "page": page,
        "size": size,
    }


def search_ingredient_synonyms(db: Session, q: str | None, selected_ingredient_id: int | None = None) -> list[dict]:
    """검색어(한글/영문/INCI/이명)와 매칭되는 표준 성분 및 등록된 동의어/이명/별칭 칩 목록을 반환한다.
    
    - 기존 등록된 성분 데이터(ingredient 테이블 및 common_names.csv 검증 목록)만 사용 (성분 지어내기 금지).
    - 나이아신과 나이아신아마이드를 동일 성분으로 간주하지 않고 표준 성분별로 엄격히 구분.
    - 검색어와 표준 성분/동의어의 매칭 성격(정확 매칭 vs 연관 성분)을 명확히 구분.
    """
    clean_q = (q or "").strip()
    if not clean_q:
        return []

    q_lower = clean_q.lower()
    # 1. 기존 search_ingredients 로직으로 매칭 성분 조회
    matched = search_ingredients(db, q=clean_q, page=1, size=20).get("items", [])
    if not matched and selected_ingredient_id:
        single = repository.select_ingredient(db, selected_ingredient_id)
        if single:
            matched = _with_marks(db, [single])

    chips: list[dict] = []
    seen_names: set[str] = set()

    for item in matched:
        iid = item["ingredient_id"]
        std_name = item["standard_name"]
        eng_name = (item.get("english_name") or "").strip()
        syn_info = INGREDIENT_SYNONYMS_DATA.get(iid, {"aliases": [], "common_names": []})

        # DB row aliases도 병합
        db_row = repository.select_ingredient(db, iid)
        db_aliases = [a.strip() for a in (db_row.get("aliases") or "").split("|") if a.strip()] if db_row else []

        # 1) 표준 한글 성분명 칩
        if std_name not in seen_names:
            seen_names.add(std_name)
            is_exact = (q_lower in std_name.lower())
            chips.append({
                "name": std_name,
                "ingredient_id": iid,
                "standard_name": std_name,
                "english_name": eng_name,
                "is_canonical": True,
                "is_exact_synonym": is_exact,
                "type": "standard",
                "product_count": item.get("product_count", 0),
                "is_selected": (selected_ingredient_id == iid) if selected_ingredient_id else False,
            })

        # 2) 등록된 이명 / 흔한 이름 / 별칭 칩
        all_aliases = list(dict.fromkeys(syn_info.get("common_names", []) + syn_info.get("aliases", []) + db_aliases))
        for alias in all_aliases:
            if alias and alias not in seen_names and alias != std_name:
                seen_names.add(alias)
                is_exact = (q_lower in alias.lower())
                chips.append({
                    "name": alias,
                    "ingredient_id": iid,
                    "standard_name": std_name,
                    "english_name": eng_name,
                    "is_canonical": False,
                    "is_exact_synonym": is_exact,
                    "type": "alias",
                    "product_count": item.get("product_count", 0),
                    "is_selected": (selected_ingredient_id == iid) if selected_ingredient_id else False,
                })

        # 3) 영문명 / INCI 이름 칩
        if eng_name and eng_name not in seen_names and eng_name != std_name:
            if q_lower in eng_name.lower():
                seen_names.add(eng_name)
                chips.append({
                    "name": eng_name,
                    "ingredient_id": iid,
                    "standard_name": std_name,
                    "english_name": eng_name,
                    "is_canonical": False,
                    "is_exact_synonym": True,
                    "type": "inci",
                    "product_count": item.get("product_count", 0),
                    "is_selected": (selected_ingredient_id == iid) if selected_ingredient_id else False,
                })

    return chips

"""ingredients 기능의 규칙 (MVP 범위 S9 성분 조회, H-8, API 명세서 3-5·4-23·4-24).

이미 있는 데이터만 쓴다. 사실 정보만 보여 주고 좋다·나쁘다 판정은 하지 않는다 (공통규칙 1.4).
- 식약처 기능성 고시 성분인지: 비교 표 🟣 색칠과 같은 11개 (products.service.FUNCTIONAL_INGREDIENT_NAMES)
- 알레르기 유발 성분인지: 고시 25종의 이름들(match_names)과 표준 이름이 같은지
- 오일류 종류와 KCIA 정의: ingredient_oil_type
- 이 성분이 들어 있는 등록 제품 수와 목록
EWG 등급은 쓰지 않는다(판정처럼 읽힘). 배합 목적·CAS 번호는 seed에 없어 넣지 않는다 (MVP 범위 S9).
"""

from sqlalchemy.orm import Session

from backend.common.errors import AppError
from backend.features.ingredients import repository
from backend.features.products.service import FUNCTIONAL_INGREDIENT_NAMES

DEFAULT_SIZE = 20
MAX_SIZE = 50
FEATURED_COUNT = 4  # 홈 "성분 아카이브" 카드에 넣는 성분 수 (H-8: 2~4건)

# 흔히 부르는 이름 → 성분 사전(KCIA 표준 이름)에서 대신 찾을 말 (12-14, M).
# 성분 사전에는 "하이알루로닉애씨드"처럼 전성분 표기만 있어 "히알루론산"으로는 안 찾아진다.
# 검색에만 쓰고 데이터·전성분 연결에는 쓰지 않는다. 낱말 전체가 왼쪽과 같을 때만 (영문은 대소문자 무시).
# 오른쪽 말은 실제 DB로 확인함. 새로 넣을 때도 DB에 그 말로 찾아지는 성분이 있는지 확인한다.
COMMON_NAMES: dict[str, list[str]] = {
    "히알루론": ["하이알루로"],
    "히알루론산": ["하이알루로"],
    "히알루론산나트륨": ["소듐하이알루로네이트"],
    "비타민c": ["아스코빅"],
    "비타민e": ["토코페"],
    "비타민a": ["레티"],
    "비타민b3": ["나이아신"],
    "비타민b5": ["판테놀"],
    "시카": ["병풀"],
    "살리실산": ["살리실릭"],
    "글리콜산": ["글라이콜릭"],
    "젖산": ["락틱애씨드"],
    "산화아연": ["징크옥사이드"],
    "이산화티타늄": ["티타늄디옥사이드"],
    "어성초": ["약모밀"],
    "트라넥삼산": ["트라넥사믹"],
    "글루타치온": ["글루타티온"],
}


def _word_groups(q: str | None) -> list[list[str]]:
    """검색어를 낱말로 나누고, 흔한 이름이면 사전에서 대신 찾을 말을 함께 붙인다."""
    return [[word, *COMMON_NAMES.get(word.lower(), [])] for word in (q or "").split()]


def _allergen_names(db: Session) -> dict[str, str]:
    """전성분에 쓰이는 이름 → 고시 알레르기 성분 이름. 예: '시트로넬롤' → '시트로넬올'."""
    names: dict[str, str] = {}
    for row in repository.select_allergens(db):
        for name in (row["match_names"] or "").split("|"):
            if name.strip():
                names[name.strip()] = row["allergen_name"]
        names[row["allergen_name"]] = row["allergen_name"]
    return names


def _with_marks(db: Session, cards: list[dict]) -> list[dict]:
    """성분 카드마다 표시 3가지를 붙인다 (IngredientSummary)."""
    allergens = _allergen_names(db)
    oils = repository.select_oil_types(db, [c["ingredient_id"] for c in cards])
    return [
        {
            **card,
            "is_functional_ingredient": card["standard_name"] in FUNCTIONAL_INGREDIENT_NAMES,
            "allergen_name": allergens.get(card["standard_name"]),
            "oil_type": oils[card["ingredient_id"]]["oil_type"] if card["ingredient_id"] in oils else None,
        }
        for card in cards
    ]


def search_ingredients(db: Session, q: str | None = None, page: int = 1, size: int = DEFAULT_SIZE) -> dict:
    """4-23. 검색어의 낱말이 모두 한글·영문 이름이나 다른 표기에 들어 있으면 찾는다.
    흔히 부르는 이름(COMMON_NAMES, 예: 히알루론산)은 사전 이름(하이알루로…)으로도 찾는다.

    검색어가 없으면 전체 목록(많은 제품에 든 성분부터). 결과가 없어도 오류가 아니다.
    """
    cards, total = repository.search(db, _word_groups(q), size, (page - 1) * size)
    return {"items": _with_marks(db, cards), "total": total, "page": page, "size": size}


def ingredient_groups(db: Session) -> dict:
    """검색 전 처음 화면의 묶음 2개: 기능성 고시 성분, 알레르기 유발 성분 (DB에 있는 것만)."""
    allergen_names = sorted({row["allergen_name"] for row in repository.select_allergens(db)})
    return {
        "functional_ingredients": _with_marks(db, repository.select_cards_by_names(db, sorted(FUNCTIONAL_INGREDIENT_NAMES))),
        "allergen_ingredients": _with_marks(db, repository.select_cards_by_names(db, allergen_names)),
    }


def featured_ingredients(db: Session, count: int = FEATURED_COUNT) -> list[dict]:
    """홈 카드용: 기능성 고시 성분 중 등록 제품에 많이 든 순서로 몇 개. 제품에 없는 성분은 뺀다."""
    cards = repository.select_cards_by_names(db, sorted(FUNCTIONAL_INGREDIENT_NAMES))
    return _with_marks(db, [c for c in cards if c["product_count"] > 0][:count])


def get_ingredient_detail(db: Session, ingredient_id: int, page: int = 1, size: int = DEFAULT_SIZE) -> dict:
    """4-24 IngredientDetail. 없는 성분이면 INGREDIENT_NOT_FOUND."""
    row = repository.select_ingredient(db, ingredient_id)
    if row is None:
        raise AppError("INGREDIENT_NOT_FOUND")
    products, total = repository.select_products(db, ingredient_id, size, (page - 1) * size)
    marked = _with_marks(db, [{**row, "product_count": total}])[0]
    oil = repository.select_oil_types(db, [ingredient_id]).get(ingredient_id)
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
        "kcia_definition": (oil or {}).get("kcia_definition") or None,
        "products": products,
        "page": page,
        "size": size,
    }

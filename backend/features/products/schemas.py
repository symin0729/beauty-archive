"""products 기능의 응답 모양 (공통규칙 3.2, API 명세서 3-1·3-3·4-1). `/docs`에 그대로 나온다."""

from pydantic import BaseModel


class ProductSummary(BaseModel):
    """3-1 제품 카드용"""

    product_id: int
    product_name: str
    clean_name: str | None = None  # 예전 저장 기록에는 이 필드가 없음
    brand: str
    category: str
    volume: str | None = None
    price: int | None = None
    image_url: str | None = None
    verification_status: str | None = None


class ProductSearch(BaseModel):
    """4-1 제품 검색 결과"""

    items: list[ProductSummary]
    total: int
    page: int
    size: int


class IngredientItem(BaseModel):
    ingredient_order: int
    raw_ingredient_name: str
    ingredient_id: int | None
    standard_name: str | None
    mapping_status: str
    is_functional_ingredient: bool = False  # v2.0: 기능성 고시 성분인지 (비교 표 🟣 색칠). v3.3: 식약처 기능성 데이터 주성분 기준


class FunctionalTag(BaseModel):
    function_id: str
    function_name: str
    ingredient_names: list[str]
    is_estimated: bool
    source_id: int | None
    mfds_report_nos: list[str] = []  # v3.1 J-2 ⑦: 식약처 보고번호·심사 품목번호 (예전 저장 기록은 [])
    spf: str | None = None  # v3.1: 자외선 차단(FT03) 줄만, 예 50+
    pa: str | None = None  # v3.1: 자외선 차단(FT03) 줄만, 예 ++++


class AllergenItem(BaseModel):
    allergen_id: int
    allergen_name: str
    raw_ingredient_name: str


class SourceInfo(BaseModel):
    source_url: str | None
    accessed_at: str | None


class OilIngredients(BaseModel):
    """v2.4 오일류 4줄 (공통규칙 1.5 oil_type): 종류별 전성분 원문 이름, 원문 순서. 없으면 []."""

    oil: list[str] = []
    essential_oil: list[str] = []
    silicone: list[str] = []
    solubilizer: list[str] = []


class GeneralTagEvidence(BaseModel):
    """v3.4 태그 B 성분 하나의 문헌 근거 요약 (데이터 담당 검토 끝난 것만). 논문 내용이고 제품 효과가 아님"""

    raw_ingredient_name: str  # 전성분 원문 이름 (ingredient_names와 같은 값)
    evidence_summary: str  # 논문 요약과 출처(저널·PMID)


class GeneralTag(BaseModel):
    """v3.0 태그 B (원료적 효능): 성분에 연구가 있다는 정보. 제품 효과가 아님 (공통규칙 1.4)"""

    function_id: str  # GT01~GT05
    function_name: str
    ingredient_names: list[str]  # 전성분 원문 이름, 원문 순서
    evidences: list[GeneralTagEvidence] = []  # v3.4: 성분마다 근거 요약, ingredient_names와 같은 순서


class ProductUsageLogIn(BaseModel):
    """v2 V1: 제품별 사용 기록 입력"""

    rating: int  # 1~5
    repurchase_intent: str  # 'yes', 'maybe', 'no'
    feel_tags: list[str] = []
    recorded_date: str | None = None  # YYYY-MM-DD (생략 시 오늘)
    season: str | None = None  # 'spring', 'summer', 'autumn', 'winter' (생략 시 날짜 기준 자동 계산)
    memo: str = ""


class ProductUsageLogUpdateIn(ProductUsageLogIn):
    """v2 V3: 제품별 사용 기록 수정 입력"""

    pass


class ProductUsageLogOut(BaseModel):
    """v2 V1: 제품별 사용 기록 출력"""

    log_id: int
    user_id: int
    product_id: int
    rating: int
    repurchase_intent: str
    feel_tags: list[str]
    recorded_date: str
    season: str
    memo: str
    created_at: str
    updated_at: str


class ProductUsageLogList(BaseModel):
    """v2 V1: 제품별 사용 기록 목록 (최신순)"""

    items: list[ProductUsageLogOut]
    total: int
    latest_rating: int | None = None
    latest_repurchase_intent: str | None = None


class ProductFacts(BaseModel):
    """3-3 제품 한 개의 사실 정보 (판정 없음)"""

    product: ProductSummary
    product_version: str | None
    ingredients_raw: str | None
    ingredients: list[IngredientItem]
    functional_check_status: str
    functional_checked_at: str | None
    functional_tags: list[FunctionalTag]
    allergens: list[AllergenItem]
    fragrance_status: str
    fragrance_names: list[str] = []  # v2.0: 23번 `향료`로 연결된 성분의 원문 이름, 원문 순서
    oil_ingredients: OilIngredients | None = None  # v2.4: 전성분이 없으면 null (예전 저장 기록도 null)
    general_tags: list[GeneralTag] | None = None  # v3.0: 전성분이 없으면 null (예전 저장 기록도 null)
    source: SourceInfo | None
    my_latest_usage_log: ProductUsageLogOut | None = None  # v2 V4: 최근 내 사용 기록 (로그인 시, 없으면 null)


class ProductDetail(ProductFacts):
    """4-2 = ProductFacts + 지금 사용자의 화장대에 있는지"""

    in_vanity: bool


class ProductRegistrationRequestIn(BaseModel):
    """제품 등록 요청 입력"""

    brand: str
    product_name: str
    category: str
    product_url: str | None = None
    comment: str | None = None


class ProductRegistrationRequestOut(BaseModel):
    """제품 등록 요청 응답"""

    request_id: int
    brand: str
    product_name: str
    category: str
    product_url: str | None = None
    comment: str | None = None
    status: str
    created_at: str


class AlternativeFilterConditions(BaseModel):
    """대체 상품 탐색 시 적용된 필터 조건 (v2 D10)"""

    category: str
    functional: str | None = None
    allergen_free: bool = False
    fragrance_free: bool = False
    min_price: int | None = None
    max_price: int | None = None
    sort: str = "default"


class ProductAlternativesOut(BaseModel):
    """대체 상품 탐색 응답 (v2 D10)"""

    base_product: ProductSummary
    applied_conditions: AlternativeFilterConditions
    items: list[ProductSummary]
    total: int
    page: int
    size: int




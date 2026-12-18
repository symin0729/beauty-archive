"""ingredients 기능의 응답 모양 (API 명세서 3-5·4-23·4-24). `/docs`에 그대로 나온다."""

from pydantic import BaseModel

from backend.features.products.schemas import ProductSummary


class IngredientSummary(BaseModel):
    """3-5 성분 카드용. 표시 3가지는 사실 정보만 (판정 아님, 공통규칙 1.4)"""

    ingredient_id: int
    standard_name: str
    english_name: str | None
    product_count: int  # 이 성분이 전성분에 들어 있는 등록 제품 수
    is_functional_ingredient: bool  # 식약처 기능성 고시 성분인지 (v3.3: 기능성 데이터 주성분 기준)
    allergen_name: str | None  # 고시 알레르기 유발 성분이면 그 고시 이름, 아니면 null
    oil_type: str | None  # 오일류면 oil / essential_oil / silicone / solubilizer, 아니면 null


class IngredientSearch(BaseModel):
    """4-23 성분 검색 결과"""

    items: list[IngredientSummary]
    total: int
    page: int
    size: int


class IngredientDetail(BaseModel):
    """4-24 성분 상세. products는 이 성분이 든 제품 (page·size로 나눔, 전체 수는 ingredient.product_count)"""

    ingredient: IngredientSummary
    aliases: list[str]
    cas_no: str | None = None
    kcia_definition: str | None = None  # 오일류 성분만 (KCIA 성분사전 "기원 및 정의" 원문)
    track_a: list[dict] | None = None  # 트랙 A 기능성화장품 보고 정보
    track_b: list[dict] | None = None  # 트랙 B 일반 원료적 효능 근거 정보 (verified)
    formulation_purposes: list[str] | None = None  # 배합목적
    products: list[ProductSummary]
    page: int
    size: int

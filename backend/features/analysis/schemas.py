"""API 명세서 3-4·4-8·4-11의 요청·응답."""
from typing import Literal
from pydantic import BaseModel, Field
from backend.features.products.schemas import ProductFacts, ProductSummary

Status = Literal['overlap_found', 'no_overlap', 'partial', 'pending']
Routine = Literal['day', 'night', 'sub1', 'sub2', 'main']


class RoutineRequest(BaseModel):
    routine_type: Routine


class ReplaceRequest(BaseModel):
    """4-9 루틴 분석 #2·#3: 바꿀 루틴·단계와 새 제품 B"""
    routine_type: Routine
    category: Literal['cleanser', 'toner', 'ampoule', 'lotion/cream', 'suncare']
    new_product_id: int


class CompareRequest(BaseModel):
    base_product_id: int
    product_ids: list[int] = Field(min_length=1, max_length=2)


class ReportProduct(BaseModel):
    product: ProductSummary
    product_version: str | None
    included: bool


class MissingItem(BaseModel):
    product_id: int | None
    reason: str
    detail: str


class CommonIngredient(BaseModel):
    ingredient_id: int
    standard_name: str
    product_ids: list[int]


class CommonResult(BaseModel):
    status: Status
    items: list[CommonIngredient]


class FunctionalTagOverlap(BaseModel):
    """같은 기능성 태그(FT01~FT05)가 2개 이상 제품에 있음"""
    function_id: str
    function_name: str
    product_ids: list[int]
    source_ids: list[int] = []


class RawName(BaseModel):
    product_id: int
    raw_ingredient_name: str


class FunctionalIngredientOverlap(BaseModel):
    """같은 기능성 고시 성분(공통규칙 2.5, 기능성 데이터 주성분 기준)이 2개 이상 제품에 있음. raw_names는 제품별 전성분 원문(함량 포함)"""
    ingredient_id: int
    standard_name: str
    product_ids: list[int]
    raw_names: list[RawName] = []


class FunctionalResult(BaseModel):
    """12-13 J1: 루틴 분석 🟠 판정 기준. 12-13 전에 저장된 결과는 status pending, 빈 목록 그대로 보여 준다"""
    status: Status = 'pending'
    items: list[FunctionalTagOverlap] = Field(default_factory=list)
    ingredients: list[FunctionalIngredientOverlap] = Field(default_factory=list)


class OverlapReport(BaseModel):
    products: list[ReportProduct]
    result_status: Status
    common_ingredients: CommonResult
    functional_overlap: FunctionalResult
    general_overlap: None = None
    missing: list[MissingItem]


class Replacement(BaseModel):
    """4-9: 바꾼 단계와 제품 A(원래 루틴 제품)·B(새 제품)"""
    category: str
    before_product: ProductSummary
    after_product: ProductSummary


class PairComparison(BaseModel):
    """4-9 #3: A·B 두 제품만 (4-11 비교 표와 같은 모양, A가 기준)"""
    base_product_id: int
    columns: list[ProductFacts]
    shared_ingredient_ids: list[int] = []


class IntegratedResult(BaseModel):
    analysis_id: int
    created_at: str
    analysis_type: Literal['routine', 'replace'] = 'routine'
    routine_type: Routine
    replacement: Replacement | None = None
    routine_report: OverlapReport
    replaced_report: OverlapReport | None = None
    pair_comparison: PairComparison | None = None
    data_version: str
    rule_version: str


class ComparisonResult(BaseModel):
    comparison_id: int
    created_at: str
    base_product_id: int
    columns: list[ProductFacts]
    shared_ingredient_ids: list[int] = []  # v2.0: 2개 이상 제품에 있는 표준 성분 번호 (예전 기록에는 없음 → [])
    data_version: str
    rule_version: str


class HistoryItem(BaseModel):
    kind: Literal['analysis', 'comparison']
    id: int
    created_at: str
    title: str
    product_names: list[str]
    url: str


class HistoryResponse(BaseModel):
    items: list[HistoryItem]

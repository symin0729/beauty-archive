"""API 명세서 3-4·4-8·4-11의 요청·응답."""
from typing import Literal
from pydantic import BaseModel, Field
from backend.features.products.schemas import ProductFacts, ProductSummary

Status = Literal['overlap_found', 'no_overlap', 'partial', 'pending']
Routine = Literal['main', 'sub1', 'sub2']


class RoutineRequest(BaseModel):
    routine_type: Routine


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


class PendingFunctional(BaseModel):
    status: Literal['pending'] = 'pending'
    items: list = Field(default_factory=list)


class OverlapReport(BaseModel):
    products: list[ReportProduct]
    result_status: Status
    common_ingredients: CommonResult
    functional_overlap: PendingFunctional
    general_overlap: None = None
    missing: list[MissingItem]


class IntegratedResult(BaseModel):
    analysis_id: int
    created_at: str
    analysis_type: Literal['routine'] = 'routine'
    routine_type: Routine
    replacement: None = None
    routine_report: OverlapReport
    replaced_report: None = None
    pair_comparison: None = None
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

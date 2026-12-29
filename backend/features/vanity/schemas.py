"""vanity 기능의 요청·응답 모양 (공통규칙 3.2, API 명세서 4-3~4-7·4-20). `/docs`에 그대로 나온다."""

from pydantic import BaseModel

from backend.features.products.schemas import ProductSummary


class RoutineStep(BaseModel):
    category: str
    product: ProductSummary | None = None
    products: list[ProductSummary] = []
    count: int = 0


class Routine(BaseModel):
    routine_type: str
    steps: list[RoutineStep]
    count: int
    title: str | None = None


class OwnedItem(BaseModel):
    product: ProductSummary
    added_at: str


class OtherGroup(BaseModel):
    category: str
    items: list[OwnedItem]


class VanityItemDetail(BaseModel):
    product: ProductSummary
    added_at: str
    opened_at: str | None = None
    expiration_date: str | None = None
    rating: int | None = None
    user_notes: str | None = None
    season: str | None = None
    is_stored: bool = False
    is_finished: bool = False
    finished_at: str | None = None
    routine_types: list[str] = []
    routine_labels: list[str] = []
    d_day: int | None = None
    d_day_label: str | None = None
    status_code: str = "unassigned"
    status_label: str = "미지정"


class Vanity(BaseModel):
    """4-3"""

    routines: list[Routine]
    other_products: list[OtherGroup]
    owned_items: list[VanityItemDetail] = []
    finished_items: list[VanityItemDetail] = []
    vanity_count: int
    finished_count: int = 0


class FinishProductOut(BaseModel):
    ok: bool = True
    product_id: int
    status_code: str = "finished"
    status_label: str = "다 썼어요"
    is_finished: bool = True
    finished_at: str


class RestoreProductOut(BaseModel):
    ok: bool = True
    product_id: int
    status_code: str = "unassigned"
    status_label: str = "미지정"
    is_finished: bool = False
    finished_at: str | None = None


class AddIn(BaseModel):
    """4-4 요청"""

    product_id: int
    routine_types: list[str] = []
    replace: bool = False


class ReplacedItem(BaseModel):
    routine_type: str
    category: str
    product_id: int


class AddOut(BaseModel):
    """4-4 응답"""

    product: ProductSummary
    added_at: str
    routine_types: list[str]
    replaced: list[ReplacedItem]


class DeleteIn(BaseModel):
    """4-20 요청"""

    product_ids: list[int]


class RemovedItem(BaseModel):
    product_id: int
    routine_types: list[str]


class DeleteOut(BaseModel):
    """4-20 응답"""

    deleted_product_ids: list[int]
    removed_from_routines: list[RemovedItem]


class RoutineItemIn(BaseModel):
    """4-6 요청"""

    product_id: int
    replace: bool = False


class RoutineOut(Routine):
    """4-6 응답: 루틴 한 개 + 바꿔서 빠진 제품"""

    replaced_product_id: int | None

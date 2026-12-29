"""profile 기능의 요청·응답 모양 (공통규칙 3.2). `/docs`에 그대로 나온다."""

from pydantic import BaseModel


class OptionItem(BaseModel):
    code: str
    label: str


class ProfileOptions(BaseModel):
    """4-15 프로필 선택지"""

    skin_type: list[OptionItem]
    sensitivity: list[OptionItem]
    sensitivity_help: str
    skin_concerns: list[OptionItem]


class Profile(BaseModel):
    """4-12 프로필. 입력한 적이 없으면 모든 값이 null / []"""

    nickname: str | None
    skin_type: str | None
    sensitivity: str | None
    skin_concerns_agreed: bool
    skin_concerns: list[str]
    skin_concerns_other: str | None
    updated_at: str | None


class ProfileIn(BaseModel):
    """4-13 저장 요청. 필수 값 검사는 service.check_profile()이 한다 (화면과 같은 문구로)."""

    nickname: str | None = None
    skin_type: str | None = None
    sensitivity: str | None = None
    skin_concerns_agreed: bool = False
    skin_concerns: list[str] = []
    skin_concerns_other: str | None = None


class SkinConsentIn(BaseModel):
    """선택 피부 상태 정보 동의 변경 요청."""

    skin_condition_agreed: bool


class SkinConsentOut(BaseModel):
    """선택 피부 상태 정보 동의 상태 응답."""

    skin_condition_agreed: bool
    skin_condition_agreed_at: str | None = None


# ── 다이어리 (아카이브) ─────────────────────────────────


class SelectedProductInfo(BaseModel):
    product_id: int
    product_name: str
    brand: str
    clean_name: str | None = None
    image_url: str | None = None
    my_latest_usage_log: dict | None = None


class DayUsageLogInfo(BaseModel):
    log_id: int
    product_id: int
    product_name: str
    brand: str
    clean_name: str | None = None
    image_url: str | None = None
    rating: int
    repurchase_intent: str
    feel_tags: list[str] = []
    recorded_date: str
    season: str
    memo: str
    created_at: str


class DiaryRecordIn(BaseModel):
    record_date: str | None = None
    skin_conditions: list[str] = []
    morning_routine_completed: bool = False
    evening_routine_completed: bool = False
    selected_product_ids: list[int] = []
    memo: str = ""


class DiaryRecordOut(BaseModel):
    id: int
    user_id: int
    record_date: str
    skin_conditions: list[str]
    morning_routine_completed: bool
    evening_routine_completed: bool
    selected_product_ids: list[int]
    selected_products: list[SelectedProductInfo] = []
    day_usage_logs: list[DayUsageLogInfo] = []
    memo: str
    created_at: str
    updated_at: str


class DiaryHistoryOut(BaseModel):
    records: list[DiaryRecordOut]
    total_count: int


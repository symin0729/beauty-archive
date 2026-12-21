"""이브 챗봇 요청·응답 모양 (명세서 §5.2.2)."""

from pydantic import BaseModel, Field, field_validator


class ChatClient(BaseModel):
    platform: str | None = None
    app_version: str | None = None


class ReplyToContext(BaseModel):
    role: str | None = None
    text_preview: str | None = None


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)
    product_id: int | None = None
    page: str | None = None
    capture_id: str | None = None
    routine_ids: list[int] | None = Field(default=None, max_length=20)
    target_product_id: int | None = None  # v1.6: 제품 되묻기에서 사용자가 고른 제품
    compare_product_id: int | None = None  # v1.4: 되묻기에서 사용자가 고른 비교 상대 제품
    base_product_id: int | None = None  # 12-21: 제품 화면 밖에서 비교할 때 먼저 고른 기준 제품
    skin_type: str | None = None
    conversation_id: str | None = None
    client: ChatClient | None = None
    reply_to: ReplyToContext | None = None
    history: list[dict] = Field(default_factory=list, max_length=6)
    vanity_product_ids: list[int] = Field(default_factory=list)

    @field_validator("history", mode="before")
    @classmethod
    def validate_history(cls, v):
        if not v or not isinstance(v, list):
            return []
        trimmed = []
        for item in v[-6:]:
            if isinstance(item, dict):
                role = str(item.get("role", "user"))
                text = str(item.get("text", ""))[:300]
                trimmed.append({"role": role, "text": text})
        return trimmed


class ChatResponse(BaseModel):
    request_id: str
    conversation_id: str
    answer: str
    answer_class: str
    intent: str | None = None
    states: dict | None = None
    facts: dict = {}
    actions: list[dict] = []
    limits: list[str] = []
    must_say: list[str] = []
    mode: str
    model: str | None = None
    latency_ms: int
    data_version: str
    rule_version: str


class HealthResponse(BaseModel):
    ok: bool
    chatbot_mode: str
    data_version: str

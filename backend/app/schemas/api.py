from pydantic import BaseModel, Field, field_validator

from app.schemas.rail import UiPayload


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    user_id: str = Field(min_length=1, max_length=128)
    session_id: str = Field(min_length=1, max_length=128)

    @field_validator("message", "user_id", "session_id")
    @classmethod
    def reject_whitespace_only(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be blank")
        return value.strip()


class TraceInfo(BaseModel):
    session_id: str
    agents: list[str] = Field(default_factory=list)
    api_mode: str
    cached_calls: int = 0
    mock_calls: int = 0
    live_calls: int = 0


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    ui_payload: UiPayload = Field(default_factory=UiPayload)
    credits_used: int = 0
    trace: TraceInfo

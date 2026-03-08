"""Request and response shapes for chat, analytics, and admin. All amounts in USD where relevant."""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    messages: list[ChatMessage]
    model_override: str | None = None
    project_tag: str | None = None
    stream: bool = False


class UsageResponse(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class CostResponse(BaseModel):
    prompt_cost_usd: float
    completion_cost_usd: float
    total_cost_usd: float
    routing_tier: str
    routing_reason: str
    citation_cost_usd: float = 0.0
    search_cost_usd: float = 0.0
    reasoning_cost_usd: float = 0.0


class ChoiceMessage(BaseModel):
    role: str = "assistant"
    content: str


class Choice(BaseModel):
    message: ChoiceMessage
    index: int = 0
    finish_reason: str | None = "stop"


class ChatCompletionResponse(BaseModel):
    id: str
    model: str
    choices: list[Choice]
    usage: UsageResponse
    cost: CostResponse


# Analytics response schemas
class SummaryResponse(BaseModel):
    total_cost_usd: float
    total_requests: int
    total_tokens: int
    requests_today: int
    cost_today_usd: float
    cost_this_week_usd: float
    cost_this_month_usd: float


class CostByModelItem(BaseModel):
    model: str
    total_cost_usd: float
    request_count: int
    total_tokens: int


class CostByDayItem(BaseModel):
    day: str
    total_cost_usd: float
    request_count: int


class CostByProjectItem(BaseModel):
    project_tag: str | None
    total_cost_usd: float
    request_count: int


class CostSavingsResponse(BaseModel):
    actual_total_usd: float
    if_all_sonar_pro_usd: float
    savings_usd: float
    savings_percent: float


class RequestListItem(BaseModel):
    request_id: UUID
    timestamp: datetime
    model_used: str
    routing_tier: str
    total_tokens: int
    total_cost_usd: float
    latency_ms: float | None
    status: str
    project_tag: str | None


class RequestDetailResponse(BaseModel):
    request_id: UUID
    timestamp: datetime
    prompt: str
    response: str | None
    model_requested: str
    model_used: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    prompt_cost_usd: float
    completion_cost_usd: float
    total_cost_usd: float
    citation_tokens: int
    search_queries_count: int
    citation_cost_usd: float
    search_cost_usd: float
    reasoning_tokens: int
    reasoning_cost_usd: float
    latency_ms: float | None
    routing_tier: str
    routing_reason: str | None
    project_tag: str | None
    cached: bool
    provider: str
    status: str
    error_message: str | None

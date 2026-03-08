"""OpenAI-style chat completions. We classify the prompt, call Perplexity, store the request and return the reply."""
import time
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core import get_pricing_config
from metrics.prometheus import request_count, token_count, cost_total, latency_histogram
from models.database import LLMRequest, get_async_session_factory, get_engine
from models.schemas import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    Choice,
    ChoiceMessage,
    CostResponse,
    UsageResponse,
)

from services.router_service import classify
from services.providers.perplexity import PerplexityProvider

router = APIRouter(prefix="/v1", tags=["chat"])


def _compute_costs(
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
    citation_tokens: int = 0,
    search_queries_count: int = 0,
    reasoning_tokens: int = 0,
) -> tuple[float, float, float, float, float, float]:
    """Costs from token counts and current pricing. Includes reasoning when present."""
    pricing = get_pricing_config()
    cfg = pricing.get(model, pricing.get("sonar", {}))
    input_per_1m = cfg.get("input_per_1m", 1.0)
    output_per_1m = cfg.get("output_per_1m", 1.0)
    citation_per_1m = cfg.get("citation_per_1m", 0.0)
    search_per_1k = cfg.get("search_per_1k", 0.0)
    reasoning_per_1m = cfg.get("reasoning_per_1m", 0.0)

    prompt_cost = (prompt_tokens / 1_000_000) * input_per_1m
    completion_cost = (completion_tokens / 1_000_000) * output_per_1m
    citation_cost = (citation_tokens / 1_000_000) * citation_per_1m
    search_cost = (search_queries_count / 1000) * search_per_1k
    reasoning_cost = (reasoning_tokens / 1_000_000) * reasoning_per_1m
    total_cost = prompt_cost + completion_cost + citation_cost + search_cost + reasoning_cost
    return prompt_cost, completion_cost, citation_cost, search_cost, reasoning_cost, total_cost


async def get_session():
    """One DB session per request. Injected by FastAPI."""
    factory = get_async_session_factory()
    async with factory() as session:
        yield session


@router.post("/chat/completions", response_model=ChatCompletionResponse)
async def chat_completions(
    body: ChatCompletionRequest,
    session: AsyncSession = Depends(get_session),
):
    if not body.messages:
        raise HTTPException(status_code=400, detail="messages required")
    text = body.messages[-1].content if body.messages else ""
    tier, model, reason = classify(text, body.model_override)
    messages = [{"role": m.role, "content": m.content} for m in body.messages]
    request_id = uuid4()
    start = time.perf_counter()
    status = "success"
    error_message = None
    content = ""
    prompt_tokens = completion_tokens = total_tokens = 0
    citation_tokens = 0
    search_queries_count = 0
    reasoning_tokens = 0
    try:
        provider = PerplexityProvider()
        result = await provider.call(model, messages)
        content = result["content"]
        usage = result["usage"]
        prompt_tokens = usage["prompt_tokens"]
        completion_tokens = usage["completion_tokens"]
        total_tokens = usage["total_tokens"]
        citation_tokens = result.get("citation_tokens", 0)
        search_queries_count = result.get("search_queries_count", 0)
        reasoning_tokens = result.get("reasoning_tokens", 0)
    except Exception as e:
        status = "error"
        error_message = str(e)
        content = ""
        raise HTTPException(status_code=502, detail=str(e))
    finally:
        latency_ms = (time.perf_counter() - start) * 1000
        prompt_cost, completion_cost, citation_cost, search_cost, reasoning_cost, total_cost = _compute_costs(
            model, prompt_tokens, completion_tokens, citation_tokens, search_queries_count, reasoning_tokens
        )
        req = LLMRequest(
            request_id=request_id,
            prompt=text,
            response=content if status == "success" else None,
            model_requested=model,
            model_used=model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            prompt_cost_usd=prompt_cost,
            completion_cost_usd=completion_cost,
            total_cost_usd=total_cost,
            citation_tokens=citation_tokens,
            search_queries_count=search_queries_count,
            citation_cost_usd=citation_cost,
            search_cost_usd=search_cost,
            reasoning_tokens=reasoning_tokens,
            reasoning_cost_usd=reasoning_cost,
            latency_ms=latency_ms,
            routing_tier=tier,
            routing_reason=reason,
            project_tag=body.project_tag,
            cached=False,
            provider="perplexity",
            status=status,
            error_message=error_message,
        )
        session.add(req)
        await session.commit()
        request_count.labels(model=model, tier=tier, status=status).inc()
        token_count.labels(model=model, tier=tier).inc(total_tokens)
        cost_total.labels(model=model, tier=tier).inc(total_cost)
        latency_histogram.labels(model=model, tier=tier).observe(latency_ms / 1000.0)

    prompt_cost, completion_cost, citation_cost, search_cost, reasoning_cost, total_cost = _compute_costs(
        model, prompt_tokens, completion_tokens, citation_tokens, search_queries_count, reasoning_tokens
    )
    return ChatCompletionResponse(
        id=str(request_id),
        model=model,
        choices=[Choice(message=ChoiceMessage(role="assistant", content=content))],
        usage=UsageResponse(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
        ),
        cost=CostResponse(
            prompt_cost_usd=round(prompt_cost, 6),
            completion_cost_usd=round(completion_cost, 6),
            total_cost_usd=round(total_cost, 6),
            routing_tier=tier,
            routing_reason=reason,
            citation_cost_usd=round(citation_cost, 6),
            search_cost_usd=round(search_cost, 6),
            reasoning_cost_usd=round(reasoning_cost, 6),
        ),
    )

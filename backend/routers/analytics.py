"""Read-only analytics over stored requests: totals, by model, by day, by project, savings, and request list/detail."""
from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import Date, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import LLMRequest, get_async_session_factory
from models.schemas import (
    CostByDayItem,
    CostByModelItem,
    CostByProjectItem,
    CostSavingsResponse,
    RequestDetailResponse,
    RequestListItem,
    SummaryResponse,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])


async def get_session():
    """DB session per request."""
    factory = get_async_session_factory()
    async with factory() as session:
        yield session


def _now_utc():
    """UTC now for today/week/month boundaries."""
    return datetime.now(timezone.utc)


@router.get("/summary", response_model=SummaryResponse)
async def summary(session: AsyncSession = Depends(get_session)):
    today_start = _now_utc().replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=today_start.weekday())
    month_start = today_start.replace(day=1)

    total_row = (await session.execute(
        select(
            func.coalesce(func.sum(LLMRequest.total_cost_usd), 0),
            func.count(LLMRequest.id),
            func.coalesce(func.sum(LLMRequest.total_tokens), 0),
        ).select_from(LLMRequest)
    )).first()

    today_row = (await session.execute(
        select(
            func.count(LLMRequest.id),
            func.coalesce(func.sum(LLMRequest.total_cost_usd), 0),
        ).select_from(LLMRequest).where(LLMRequest.timestamp >= today_start)
    )).one_or_none() or (0, 0.0)

    week_row = (await session.execute(
        select(func.coalesce(func.sum(LLMRequest.total_cost_usd), 0)).select_from(LLMRequest).where(
            LLMRequest.timestamp >= week_start
        )
    )).scalar() or 0.0

    month_row = (await session.execute(
        select(func.coalesce(func.sum(LLMRequest.total_cost_usd), 0)).select_from(LLMRequest).where(
            LLMRequest.timestamp >= month_start
        )
    )).scalar() or 0.0

    tr = total_row or (0.0, 0, 0)
    return SummaryResponse(
        total_cost_usd=round(float(tr[0]), 6),
        total_requests=tr[1],
        total_tokens=tr[2] or 0,
        requests_today=today_row[0],
        cost_today_usd=round(float(today_row[1]), 6),
        cost_this_week_usd=round(float(week_row), 6),
        cost_this_month_usd=round(float(month_row), 6),
    )


@router.get("/cost-by-model")
async def cost_by_model(session: AsyncSession = Depends(get_session)):
    rows = (await session.execute(
        select(
            LLMRequest.model_used,
            func.sum(LLMRequest.total_cost_usd),
            func.count(LLMRequest.id),
            func.sum(LLMRequest.total_tokens),
        ).select_from(LLMRequest).group_by(LLMRequest.model_used)
    )).all()
    return [CostByModelItem(model=r[0], total_cost_usd=round(float(r[1]), 6), request_count=r[2], total_tokens=r[3] or 0) for r in rows]


@router.get("/cost-by-day")
async def cost_by_day(
    days: int = Query(30, ge=1, le=365),
    session: AsyncSession = Depends(get_session),
):
    since = _now_utc() - timedelta(days=days)
    day_col = cast(func.date_trunc("day", LLMRequest.timestamp), Date)
    rows = (await session.execute(
        select(
            day_col.label("day"),
            func.sum(LLMRequest.total_cost_usd),
            func.count(LLMRequest.id),
        ).select_from(LLMRequest).where(LLMRequest.timestamp >= since).group_by(day_col)
    )).all()
    return [CostByDayItem(day=str(r[0]) if r[0] is not None else "", total_cost_usd=round(float(r[1] or 0), 6), request_count=r[2] or 0) for r in rows]


@router.get("/cost-by-project")
async def cost_by_project(session: AsyncSession = Depends(get_session)):
    rows = (await session.execute(
        select(
            LLMRequest.project_tag,
            func.sum(LLMRequest.total_cost_usd),
            func.count(LLMRequest.id),
        ).select_from(LLMRequest).group_by(LLMRequest.project_tag)
    )).all()
    return [CostByProjectItem(project_tag=r[0], total_cost_usd=round(float(r[1]), 6), request_count=r[2]) for r in rows]


@router.get("/cost-savings", response_model=CostSavingsResponse)
async def cost_savings(session: AsyncSession = Depends(get_session)):
    from core import get_pricing_config
    pricing = get_pricing_config()
    sonar_pro = pricing.get("sonar-pro", {})
    input_per_1m = sonar_pro.get("input_per_1m", 3.0)
    output_per_1m = sonar_pro.get("output_per_1m", 15.0)
    actual_row = (await session.execute(
        select(func.coalesce(func.sum(LLMRequest.total_cost_usd), 0)).select_from(LLMRequest)
    )).scalar()
    actual_total = float(actual_row or 0)
    # If all requests had used sonar-pro: sum of (prompt_tokens/1e6*input + completion_tokens/1e6*output)
    hypothetical = (await session.execute(
        select(
            func.coalesce(func.sum(LLMRequest.prompt_tokens), 0),
            func.coalesce(func.sum(LLMRequest.completion_tokens), 0),
        ).select_from(LLMRequest)
    )).one()
    hyp_cost = (hypothetical[0] / 1_000_000 * input_per_1m) + (hypothetical[1] / 1_000_000 * output_per_1m)
    savings = hyp_cost - actual_total
    savings_pct = (savings / hyp_cost * 100) if hyp_cost else 0.0
    return CostSavingsResponse(
        actual_total_usd=round(actual_total, 6),
        if_all_sonar_pro_usd=round(hyp_cost, 6),
        savings_usd=round(savings, 6),
        savings_percent=round(savings_pct, 2),
    )


@router.get("/requests", response_model=list[RequestListItem])
async def list_requests(
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_session),
):
    rows = (await session.execute(
        select(LLMRequest).order_by(LLMRequest.timestamp.desc()).limit(limit).offset(offset)
    )).scalars().all()
    return [
        RequestListItem(
            request_id=r.request_id,
            timestamp=r.timestamp,
            model_used=r.model_used,
            routing_tier=r.routing_tier,
            total_tokens=r.total_tokens,
            total_cost_usd=r.total_cost_usd,
            latency_ms=r.latency_ms,
            status=r.status,
            project_tag=r.project_tag,
        )
        for r in rows
    ]


@router.get("/requests/{request_id}", response_model=RequestDetailResponse)
async def get_request(
    request_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    from fastapi import HTTPException
    result = await session.execute(select(LLMRequest).where(LLMRequest.request_id == request_id))
    r = result.scalar_one_or_none()
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")
    return RequestDetailResponse(
        request_id=r.request_id,
        timestamp=r.timestamp,
        prompt=r.prompt,
        response=r.response,
        model_requested=r.model_requested,
        model_used=r.model_used,
        prompt_tokens=r.prompt_tokens,
        completion_tokens=r.completion_tokens,
        total_tokens=r.total_tokens,
        prompt_cost_usd=r.prompt_cost_usd,
        completion_cost_usd=r.completion_cost_usd,
        total_cost_usd=r.total_cost_usd,
        citation_tokens=r.citation_tokens,
        search_queries_count=r.search_queries_count,
        citation_cost_usd=r.citation_cost_usd,
        search_cost_usd=r.search_cost_usd,
        reasoning_tokens=getattr(r, "reasoning_tokens", 0),
        reasoning_cost_usd=getattr(r, "reasoning_cost_usd", 0.0),
        latency_ms=r.latency_ms,
        routing_tier=r.routing_tier,
        routing_reason=r.routing_reason,
        project_tag=r.project_tag,
        cached=r.cached,
        provider=r.provider,
        status=r.status,
        error_message=r.error_message,
    )

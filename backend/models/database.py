"""One table, llm_requests, plus async engine and session factory. init_db creates tables and adds reasoning columns if missing."""
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from core import get_settings


class Base(DeclarativeBase):
    pass


class LLMRequest(Base):
    """One row per chat completion. Stores prompt, response, tokens, costs, tier, latency."""
    __tablename__ = "llm_requests"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    request_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), unique=True, default=uuid4)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    response: Mapped[str] = mapped_column(Text, nullable=True)
    model_requested: Mapped[str] = mapped_column(String(64), nullable=False)
    model_used: Mapped[str] = mapped_column(String(64), nullable=False)
    prompt_tokens: Mapped[int] = mapped_column(Integer, default=0)
    completion_tokens: Mapped[int] = mapped_column(Integer, default=0)
    total_tokens: Mapped[int] = mapped_column(Integer, default=0)
    prompt_cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    completion_cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    total_cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    citation_tokens: Mapped[int] = mapped_column(Integer, default=0)
    search_queries_count: Mapped[int] = mapped_column(Integer, default=0)
    citation_cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    search_cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    reasoning_tokens: Mapped[int] = mapped_column(Integer, default=0)
    reasoning_cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    latency_ms: Mapped[float] = mapped_column(Float, nullable=True)
    routing_tier: Mapped[str] = mapped_column(String(32), nullable=False)
    routing_reason: Mapped[str] = mapped_column(String(256), nullable=True)
    project_tag: Mapped[str | None] = mapped_column(String(128), nullable=True)
    cached: Mapped[bool] = mapped_column(Boolean, default=False)
    provider: Mapped[str] = mapped_column(String(32), default="perplexity")
    status: Mapped[str] = mapped_column(String(16), default="success")
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)


_engine = None


def get_engine():
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_async_engine(
            settings.database_url,
            echo=False,
        )
    return _engine


def get_async_session_factory():
    return async_sessionmaker(
        get_engine(), class_=AsyncSession, expire_on_commit=False, autoflush=False
    )


async def init_db(engine=None):
    if engine is None:
        engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # Add reasoning columns if missing (existing DBs)
    from sqlalchemy import text
    async with engine.begin() as conn:
        await conn.execute(text("""
            DO $$
            BEGIN
                IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema = 'public' AND table_name = 'llm_requests' AND column_name = 'reasoning_tokens') THEN
                    ALTER TABLE llm_requests ADD COLUMN reasoning_tokens INTEGER DEFAULT 0;
                END IF;
                IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema = 'public' AND table_name = 'llm_requests' AND column_name = 'reasoning_cost_usd') THEN
                    ALTER TABLE llm_requests ADD COLUMN reasoning_cost_usd DOUBLE PRECISION DEFAULT 0;
                END IF;
            END $$;
        """))


async def get_session() -> AsyncSession:
    factory = get_async_session_factory()
    async with factory() as session:
        yield session

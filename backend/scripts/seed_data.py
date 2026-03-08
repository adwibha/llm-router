#!/usr/bin/env python3
"""Insert 100 synthetic LLMRequest rows for dashboard demo. Run from backend container."""
import asyncio
import os
import random
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from models.database import Base, LLMRequest

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql+asyncpg://user:pass@postgres:5432/llmrouter")
MODELS = ["sonar", "sonar-pro", "sonar-deep-research"]
TIERS = ["simple", "medium", "complex"]
PROJECT_TAGS = ["webapp", "api", "research", "internal", None]


def random_date(days_back=30):
    now = datetime.now(timezone.utc)
    delta = random.uniform(0, days_back)
    return now - timedelta(days=delta)


async def seed():
    engine = create_async_engine(DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        for i in range(100):
            model = random.choice(MODELS)
            tier = TIERS[MODELS.index(model)] if model in MODELS else random.choice(TIERS)
            prompt_tokens = random.randint(10, 500)
            completion_tokens = random.randint(20, 800)
            total_tokens = prompt_tokens + completion_tokens
            citation_tokens = 0
            search_queries = 0
            reasoning_tokens = 0
            cit_cost = 0.0
            s_cost = 0.0
            reasoning_cost = 0.0
            if model == "sonar":
                p_cost = prompt_tokens / 1e6
                c_cost = completion_tokens / 1e6
            elif model == "sonar-pro":
                p_cost = prompt_tokens / 1e6 * 3
                c_cost = completion_tokens / 1e6 * 15
            else:
                p_cost = prompt_tokens / 1e6 * 2
                c_cost = completion_tokens / 1e6 * 8
                citation_tokens = random.randint(0, 500)
                search_queries = random.randint(0, 3)
                reasoning_tokens = random.randint(0, 2000)
                cit_cost = citation_tokens / 1e6 * 2
                s_cost = search_queries / 1000 * 5
                reasoning_cost = reasoning_tokens / 1e6 * 3
            total_cost = p_cost + c_cost + cit_cost + s_cost + reasoning_cost

            req = LLMRequest(
                request_id=uuid4(),
                timestamp=random_date(),
                prompt=f"Synthetic prompt {i} with some text for demo.",
                response=f"Synthetic response {i}.",
                model_requested=model,
                model_used=model,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                prompt_cost_usd=p_cost,
                completion_cost_usd=c_cost,
                total_cost_usd=total_cost,
                citation_tokens=citation_tokens,
                search_queries_count=search_queries,
                citation_cost_usd=cit_cost,
                search_cost_usd=s_cost,
                reasoning_tokens=reasoning_tokens,
                reasoning_cost_usd=reasoning_cost,
                latency_ms=random.uniform(200, 3000),
                routing_tier=tier,
                routing_reason=f"seed:{tier}",
                project_tag=random.choice(PROJECT_TAGS),
                cached=False,
                provider="perplexity",
                status="success",
                error_message=None,
            )
            session.add(req)
        await session.commit()
    await engine.dispose()
    print("Seeded 100 synthetic LLMRequest rows.")


if __name__ == "__main__":
    asyncio.run(seed())

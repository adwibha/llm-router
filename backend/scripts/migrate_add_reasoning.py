#!/usr/bin/env python3
"""Add reasoning_tokens and reasoning_cost_usd columns if missing. Run once on existing DBs."""
import asyncio
import os

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql+asyncpg://user:pass@postgres:5432/llmrouter")


async def migrate():
    engine = create_async_engine(DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.execute(text("""
            DO $$
            BEGIN
                IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'llm_requests' AND column_name = 'reasoning_tokens') THEN
                    ALTER TABLE llm_requests ADD COLUMN reasoning_tokens INTEGER DEFAULT 0;
                END IF;
                IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'llm_requests' AND column_name = 'reasoning_cost_usd') THEN
                    ALTER TABLE llm_requests ADD COLUMN reasoning_cost_usd DOUBLE PRECISION DEFAULT 0;
                END IF;
            END $$;
        """))
    await engine.dispose()
    print("Migration complete: reasoning_tokens and reasoning_cost_usd columns added if missing.")


if __name__ == "__main__":
    asyncio.run(migrate())

#!/usr/bin/env python3
"""Truncate llm_requests table so only real request data is shown. Run from backend container."""
import asyncio
import os

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql+asyncpg://user:pass@postgres:5432/llmrouter")


async def clear():
    engine = create_async_engine(DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.execute(text("TRUNCATE TABLE llm_requests RESTART IDENTITY CASCADE"))
    await engine.dispose()
    print("Cleared all rows from llm_requests. Dashboard and Grafana will show only new (real) data.")


if __name__ == "__main__":
    asyncio.run(clear())

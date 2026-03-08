"""Session-scoped event loop; client: HTTP to running backend or ASGI in-process."""
import asyncio
import os
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

pytest_plugins = ["pytest_asyncio"]

RUNNING_BACKEND_URL = os.environ.get("RUNNING_BACKEND_URL")


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    if RUNNING_BACKEND_URL:
        async with AsyncClient(base_url=RUNNING_BACKEND_URL, timeout=30.0) as ac:
            yield ac
    else:
        from main import app
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            yield ac

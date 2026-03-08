"""Test POST /v1/chat/completions with mocked Perplexity response."""
import os
import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_chat_completions_requires_messages(client: AsyncClient):
    r = await client.post("/v1/chat/completions", json={})
    assert r.status_code in (400, 422)


@pytest.mark.asyncio
async def test_chat_completions_empty_messages(client: AsyncClient):
    r = await client.post("/v1/chat/completions", json={"messages": []})
    assert r.status_code in (400, 422)


@pytest.mark.asyncio
async def test_chat_completions_mocked_perplexity(client: AsyncClient):
    # When hitting real backend (RUNNING_BACKEND_URL), we cannot mock; just check endpoint responds.
    if os.environ.get("RUNNING_BACKEND_URL"):
        r = await client.post(
            "/v1/chat/completions",
            json={"messages": [{"role": "user", "content": "hello"}], "stream": False},
        )
        # 200 with real API key, or 502/401 without
        assert r.status_code in (200, 401, 402, 502)
        if r.status_code == 200:
            data = r.json()
            assert "choices" in data and "cost" in data
        return
    with patch("routers.chat.PerplexityProvider") as MockProvider:
        mock_instance = AsyncMock()
        mock_instance.call.return_value = {
            "content": "Hello, world!",
            "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
            "citation_tokens": 0,
            "search_queries_count": 0,
            "reasoning_tokens": 0,
        }
        MockProvider.return_value = mock_instance

        r = await client.post(
            "/v1/chat/completions",
            json={
                "messages": [{"role": "user", "content": "hello"}],
                "stream": False,
            },
        )
        if r.status_code != 200:
            raise AssertionError(f"Expected 200, got {r.status_code}: {r.text}")
        data = r.json()
        assert "choices" in data
        assert len(data["choices"]) >= 1
        assert data["choices"][0]["message"]["content"] == "Hello, world!"
        assert data["usage"]["prompt_tokens"] == 10
        assert data["usage"]["completion_tokens"] == 5
        assert "cost" in data
        assert data["cost"]["routing_tier"] in ("simple", "medium", "complex")

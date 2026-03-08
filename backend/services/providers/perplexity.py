"""Calls Perplexity chat/completions. No streaming. Reads usage and optional reasoning_tokens from the response."""
import time
from typing import Any

import httpx
from core import get_settings
from services.providers.base import Provider


class PerplexityProvider(Provider):
    def __init__(self) -> None:
        self.settings = get_settings()

    async def call(
        self,
        model: str,
        messages: list[dict[str, str]],
    ) -> dict[str, Any]:
        url = f"{self.settings.pplx_base_url.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.settings.pplx_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": 1024,
            "temperature": 0.2,
        }
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()

        choices = data.get("choices", [])
        content = ""
        if choices and len(choices) > 0:
            content = choices[0].get("message", {}).get("content", "") or ""

        usage = data.get("usage", {})
        prompt_tokens = int(usage.get("prompt_tokens", 0))
        completion_tokens = int(usage.get("completion_tokens", 0))
        total_tokens = int(usage.get("total_tokens", 0)) or (prompt_tokens + completion_tokens)

        citation_tokens = int(usage.get("citation_tokens", 0))
        search_queries_count = int(data.get("search_queries_count", 0))
        if model == "sonar-deep-research" and search_queries_count == 0:
            search_queries_count = 1
        reasoning_tokens = int(usage.get("reasoning_tokens", 0))

        return {
            "content": content,
            "usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": total_tokens,
            },
            "citation_tokens": citation_tokens,
            "search_queries_count": search_queries_count,
            "reasoning_tokens": reasoning_tokens,
            "raw": data,
        }

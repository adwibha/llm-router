"""Abstract provider. Implement call(model, messages) and return content, usage, and optional citation/search/reasoning fields."""
from abc import ABC, abstractmethod
from typing import Any


class Provider(ABC):
    @abstractmethod
    async def call(
        self,
        model: str,
        messages: list[dict[str, str]],
    ) -> dict[str, Any]:
        """Return dict with content (str), usage (prompt_tokens, completion_tokens, total_tokens), and optional citation_tokens, search_queries_count, reasoning_tokens."""
        pass

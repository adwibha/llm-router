"""App settings (env) and per-model pricing. Admin can override pricing at runtime."""
from functools import lru_cache
from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


# Default Perplexity pricing per 1M tokens (or per 1k for search). Update for your provider.
DEFAULT_PRICING: dict[str, dict[str, float]] = {
    "sonar": {
        "input_per_1m": 1.00,
        "output_per_1m": 1.00,
        "citation_per_1m": 0.0,
        "search_per_1k": 0.0,
        "reasoning_per_1m": 0.0,
    },
    "sonar-pro": {
        "input_per_1m": 3.00,
        "output_per_1m": 15.00,
        "citation_per_1m": 0.0,
        "search_per_1k": 0.0,
        "reasoning_per_1m": 0.0,
    },
    "sonar-deep-research": {
        "input_per_1m": 2.00,
        "output_per_1m": 8.00,
        "citation_per_1m": 2.00,
        "search_per_1k": 5.00,
        "reasoning_per_1m": 3.00,
    },
}

MODELS_BY_TIER = {
    "simple": "sonar",
    "medium": "sonar-pro",
    "complex": "sonar-deep-research",
}

VALID_MODELS = ["sonar", "sonar-pro", "sonar-deep-research"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = Field(
        default="postgresql+asyncpg://user:pass@localhost:5432/llmrouter",
        description="PostgreSQL connection URL with asyncpg driver",
    )
    pplx_api_key: str = Field(default="", description="Perplexity API key")
    pplx_base_url: str = Field(default="https://api.perplexity.ai", description="Perplexity API base URL")


@lru_cache
def get_settings() -> Settings:
    return Settings()


def get_pricing() -> dict[str, dict[str, float]]:
    """Return current pricing (can be updated at runtime via admin)."""
    return dict(DEFAULT_PRICING)


# In-memory override. Admin POST /admin/pricing sets this.
_pricing_override: dict[str, dict[str, float]] | None = None


def set_pricing_override(pricing: dict[str, Any]) -> None:
    global _pricing_override
    _pricing_override = pricing


def get_pricing_config() -> dict[str, dict[str, float]]:
    if _pricing_override is not None:
        return _pricing_override
    return get_pricing()

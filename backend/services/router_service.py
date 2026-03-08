"""Classify a prompt into simple/medium/complex and pick the model. Keywords override token count."""
from __future__ import annotations

from core import MODELS_BY_TIER, VALID_MODELS


COMPLEX_SIGNALS = [
    "research",
    "analyze",
    "comprehensive",
    "detailed analysis",
    "in-depth",
    "investigate",
    "evaluate",
    "architecture",
    "explain in detail",
]

MEDIUM_SIGNALS = [
    "explain",
    "describe",
    "steps",
    "how would",
    "how do",
    "pros and cons",
    "compare",
    "structure",
    "deploy",
]

SIMPLE_SIGNALS = [
    "what is",
    "define",
    "hello",
    "hi",
    "thanks",
    "yes",
    "no",
    "list",
]


def _estimate_tokens(prompt: str) -> int:
    """Rough token count from word count. Caller passes the full user message."""
    return len((prompt or "").strip().split())


def _token_tier(tokens: int) -> str:
    if tokens < 50:
        return "simple"
    if tokens <= 200:
        return "medium"
    return "complex"


def _keyword_tier(prompt_lower: str) -> str | None:
    for s in COMPLEX_SIGNALS:
        if s in prompt_lower:
            return "complex"
    for s in MEDIUM_SIGNALS:
        if s in prompt_lower:
            return "medium"
    for s in SIMPLE_SIGNALS:
        if s in prompt_lower:
            return "simple"
    return None


    if model_override and model_override in VALID_MODELS:
        tier = next((t for t, m in MODELS_BY_TIER.items() if m == model_override), "medium")
        return tier, model_override, f"override:{model_override}"

    full_prompt = (prompt or "").strip()
    tokens = _estimate_tokens(full_prompt)
    token_t = _token_tier(tokens)
    prompt_lower = full_prompt.lower()
    kw_tier = _keyword_tier(prompt_lower)

    if kw_tier == "complex":
        tier = "complex"
        reason = "keyword:complex"
    elif kw_tier == "medium":
        tier = "medium"
        reason = "keyword:medium"
    elif kw_tier == "simple":
        tier = "simple"
        reason = "keyword:simple"
    else:
        tier = token_t
        reason = f"tokens:{tokens}"

    model = MODELS_BY_TIER[tier]
    return tier, model, reason

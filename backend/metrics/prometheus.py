"""Counters and histogram for Grafana. Labels: model, tier, and status where applicable."""
from prometheus_client import Counter, Histogram

request_count = Counter(
    "llm_router_requests_total",
    "Total LLM requests",
    ["model", "tier", "status"],
)
token_count = Counter(
    "llm_router_tokens_total",
    "Total tokens (prompt + completion)",
    ["model", "tier"],
)
cost_total = Counter(
    "llm_router_cost_usd_total",
    "Total cost in USD",
    ["model", "tier"],
)
latency_histogram = Histogram(
    "llm_router_latency_seconds",
    "Request latency in seconds",
    ["model", "tier"],
    buckets=(0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0),
)

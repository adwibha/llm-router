#!/usr/bin/env python3
"""Send 5 prompts (1 simple, 2 medium, 2 complex) to POST /v1/chat/completions. Run from backend container."""
import os
import sys

import httpx

BASE = os.environ.get("LLM_ROUTER_URL", "http://backend:8000")

SIMPLE = ["What is Python?"]
MEDIUM = [
    "Explain how HTTP works and what status codes mean.",
    "Compare Redis and Memcached for caching.",
]
COMPLEX = [
    "Research and analyze the history of the Roman Empire, including economic and military factors.",
    "Provide a comprehensive, detailed analysis of climate change impacts on coastal cities.",
]


def run():
    all_results = []
    with httpx.Client(timeout=180.0) as client:
        for label, prompts in [("simple", SIMPLE), ("medium", MEDIUM), ("complex", COMPLEX)]:
            for i, prompt in enumerate(prompts):
                n = len(prompts)
                print(f"\n[{label}] {i+1}/{n}: {prompt[:60]}...")
                try:
                    r = client.post(
                        f"{BASE}/v1/chat/completions",
                        json={
                            "messages": [{"role": "user", "content": prompt}],
                            "stream": False,
                        },
                    )
                    r.raise_for_status()
                    data = r.json()
                    cost = data.get("cost", {})
                    tier = cost.get("routing_tier", "?")
                    reason = cost.get("routing_reason", "?")
                    total_usd = cost.get("total_cost_usd", 0)
                    model = data.get("model", "?")
                    usage = data.get("usage", {})
                    tokens = usage.get("total_tokens", 0)
                    print(f"  -> tier={tier}, model={model}, reason={reason}, tokens={tokens}, cost=${total_usd:.6f}")
                    all_results.append(
                        {"label": label, "prompt": prompt[:40], "tier": tier, "model": model, "cost": total_usd, "tokens": tokens}
                    )
                except Exception as e:
                    print(f"  -> ERROR: {e}")
                    all_results.append({"label": label, "prompt": prompt[:40], "tier": "error", "model": "-", "cost": 0, "tokens": 0})

    print("\n" + "=" * 80)
    print("COST SUMMARY")
    print("=" * 80)
    total_cost = sum(x["cost"] for x in all_results)
    total_tokens = sum(x["tokens"] for x in all_results)
    print(f"{'Label':<10} {'Prompt':<42} {'Tier':<10} {'Model':<22} {'Tokens':>8} {'Cost ($)':>12}")
    print("-" * 80)
    for row in all_results:
        print(f"{row['label']:<10} {row['prompt']:<42} {row['tier']:<10} {row['model']:<22} {row['tokens']:>8} {row['cost']:>12.6f}")
    print("-" * 80)
    print(f"{'TOTAL':<10} {'':<42} {'':<10} {'':<22} {total_tokens:>8} {total_cost:>12.6f}")
    print()
    print("Note: Total above is an estimate (input/output/citation/search only).")
    print("Perplexity may bill under different names (e.g. reasoning-pro) and include")
    print("reasoning tokens; actual invoice can be higher. See README 'Cost estimate vs Perplexity billing'.")
    return 0


if __name__ == "__main__":
    sys.exit(run())

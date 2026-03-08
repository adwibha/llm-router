"""Test routing logic: simple / medium / complex classification."""
import pytest
from services.router_service import classify


def test_simple_by_tokens():
    # < 50 tokens, no strong keyword
    prompt = "what is python"
    tier, model, reason = classify(prompt)
    assert tier == "simple"
    assert model == "sonar"
    assert "tokens" in reason or "keyword" in reason


def test_simple_keyword_what_is():
    tier, model, _ = classify("what is machine learning?")
    assert tier == "simple"
    assert model == "sonar"


def test_simple_keyword_hello():
    tier, model, _ = classify("hello")
    assert tier == "simple"
    assert model == "sonar"


def test_medium_by_tokens():
    # 50-200 tokens
    prompt = " ".join(["word"] * 75)
    tier, model, reason = classify(prompt)
    assert tier == "medium"
    assert model == "sonar-pro"
    assert "tokens" in reason


def test_medium_keyword_compare():
    tier, model, reason = classify("Compare Redis and Memcached for caching.")
    assert tier == "medium"
    assert model == "sonar-pro"
    assert "keyword" in reason and "medium" in reason.lower()


def test_medium_keyword_explain():
    tier, model, reason = classify("Explain how HTTP works and what status codes mean.")
    assert tier == "medium"
    assert model == "sonar-pro"
    assert "keyword" in reason


def test_medium_keyword_describe():
    tier, model, _ = classify("Describe the steps to deploy a containerized app to production.")
    assert tier == "medium"
    assert model == "sonar-pro"


def test_complex_by_tokens():
    prompt = " ".join(["word"] * 250)
    tier, model, _ = classify(prompt)
    assert tier == "complex"
    assert model == "sonar-deep-research"


def test_complex_keyword_research():
    tier, model, reason = classify("I need you to research the history of Rome.")
    assert tier == "complex"
    assert model == "sonar-deep-research"
    assert "keyword" in reason or "complex" in reason.lower()


def test_complex_keyword_analyze():
    tier, model, _ = classify("Please analyze the following code in detail.")
    assert tier == "complex"
    assert model == "sonar-deep-research"


def test_complex_keyword_detailed_analysis():
    tier, model, _ = classify("Give me a detailed analysis of the market.")
    assert tier == "complex"
    assert model == "sonar-deep-research"


def test_override():
    tier, model, reason = classify("hello", model_override="sonar-pro")
    assert model == "sonar-pro"
    assert "override" in reason


def test_override_complex_model():
    tier, model, _ = classify("random text here", model_override="sonar-deep-research")
    assert model == "sonar-deep-research"

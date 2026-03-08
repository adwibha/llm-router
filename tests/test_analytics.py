"""Test analytics endpoints with seeded data."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_summary(client: AsyncClient):
    r = await client.get("/analytics/summary")
    assert r.status_code == 200
    data = r.json()
    assert "total_cost_usd" in data
    assert "total_requests" in data
    assert "total_tokens" in data
    assert "requests_today" in data
    assert "cost_today_usd" in data


@pytest.mark.asyncio
async def test_cost_by_model(client: AsyncClient):
    r = await client.get("/analytics/cost-by-model")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


@pytest.mark.asyncio
async def test_cost_by_day(client: AsyncClient):
    r = await client.get("/analytics/cost-by-day", params={"days": 7})
    assert r.status_code == 200
    assert isinstance(r.json(), list)


@pytest.mark.asyncio
async def test_cost_by_project(client: AsyncClient):
    r = await client.get("/analytics/cost-by-project")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


@pytest.mark.asyncio
async def test_cost_savings(client: AsyncClient):
    r = await client.get("/analytics/cost-savings")
    assert r.status_code == 200
    data = r.json()
    assert "actual_total_usd" in data
    assert "if_all_sonar_pro_usd" in data
    assert "savings_usd" in data
    assert "savings_percent" in data


@pytest.mark.asyncio
async def test_requests_list(client: AsyncClient):
    r = await client.get("/analytics/requests", params={"limit": 10, "offset": 0})
    assert r.status_code == 200
    assert isinstance(r.json(), list)

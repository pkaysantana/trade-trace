"""Health endpoint tests."""

import pytest
from httpx import ASGITransport, AsyncClient

import src.api.main as api_main


@pytest.mark.asyncio
async def test_health_does_not_initialize_live_gateway(monkeypatch):
    """Health checks must remain local and avoid live Hyperliquid setup."""

    def fail_if_gateway_is_constructed(*args, **kwargs):
        raise AssertionError("/health should not construct HLPublicGateway")

    monkeypatch.setattr(api_main, "HLPublicGateway", fail_if_gateway_is_constructed)

    transport = ASGITransport(app=api_main.app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

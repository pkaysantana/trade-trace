"""
Pytest configuration and shared fixtures.
"""
from typing import Optional

import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from src.api.main import app, get_datasource
from src.core.entities.deposit import DepositResponse
from src.core.entities.trade import TradeResponse


class FakeDataSource:
    """Deterministic in-memory datasource for API tests."""

    async def get_trades(
        self,
        user: str,
        coin: str,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
    ) -> list[TradeResponse]:
        trades = [
            TradeResponse(
                time_ms=1700000000000,
                coin=coin,
                side="Long",
                sz=1.0,
                px=40000.0,
                fee=1.5,
                closed_pnl=125.0,
                builder_id="0xbuilder",
                hash="0xtrade1",
            ),
            TradeResponse(
                time_ms=1705000000000,
                coin=coin,
                side="Short",
                sz=0.5,
                px=41000.0,
                fee=0.75,
                closed_pnl=-20.0,
                builder_id="0xbuilder",
                hash="0xtrade2",
            ),
        ]
        return [
            trade
            for trade in trades
            if (start_time is None or trade.time_ms >= start_time)
            and (end_time is None or trade.time_ms <= end_time)
        ]

    async def get_active_users(self, coin: str, start_time: int) -> list[str]:
        return [
            "0x31ca8395cf837de08b24da3f660e77761dfb974b",
            "0xdfc7170a41764724040e34c9c11816f19934145c",
        ]

    async def get_historical_equity(self, user: str, timestamp: int) -> float:
        return 1000.0

    async def get_user_deposits(
        self,
        user: str,
        from_ms: Optional[int] = None,
        to_ms: Optional[int] = None,
    ) -> list[DepositResponse]:
        deposits = [
            DepositResponse(
                timestamp_ms=1701000000000,
                asset="USDC",
                amount=500.0,
                tx_hash="0xdeposit1",
            ),
            DepositResponse(
                timestamp_ms=1702000000000,
                asset="USDC",
                amount=-100.0,
                tx_hash="0xwithdraw1",
            ),
        ]
        return [
            deposit
            for deposit in deposits
            if (from_ms is None or deposit.timestamp_ms >= from_ms)
            and (to_ms is None or deposit.timestamp_ms <= to_ms)
        ]

    async def get_current_position(self, user: str, coin: str) -> dict:
        return {
            "netSize": 0.5,
            "entryPx": 40500.0,
            "liqPx": 32000.0,
            "unrealizedPnl": 30.0,
            "marginUsed": 100.0,
            "leverage": 5.0,
        }

    async def get_account_value(self, user: str) -> float:
        return 2000.0


@pytest_asyncio.fixture
async def client():
    """Async HTTP client for testing FastAPI endpoints."""
    app.dependency_overrides[get_datasource] = lambda: FakeDataSource()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()

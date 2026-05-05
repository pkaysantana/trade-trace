from typing import List, Optional

from src.core.entities.deposit import DepositResponse
from src.core.entities.trade import TradeResponse
from src.core.interfaces.datasource import IDataSource


class LocalMockDataSource(IDataSource):
    """Small deterministic datasource useful for local experiments.

    Tests define their own fake in ``tests/conftest.py`` so API tests stay fully
    isolated from application fixtures.
    """

    async def get_trades(
        self,
        user: str,
        coin: str,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
    ) -> List[TradeResponse]:
        trades = [
            TradeResponse(
                time_ms=1700000000000,
                coin=coin,
                side="Long",
                sz=1.0,
                px=40000.0,
                fee=0.1,
                builder_id="0xmock",
                closed_pnl=50.0,
            )
        ]
        return [
            trade
            for trade in trades
            if (start_time is None or trade.time_ms >= start_time)
            and (end_time is None or trade.time_ms <= end_time)
        ]

    async def get_active_users(self, coin: str, start_time: int) -> List[str]:
        return ["0xmockuser1", "0xmockuser2"]

    async def get_historical_equity(self, user: str, timestamp: int) -> float:
        return 1000.0

    async def get_user_deposits(
        self,
        user: str,
        from_ms: Optional[int] = None,
        to_ms: Optional[int] = None,
    ) -> List[DepositResponse]:
        return []

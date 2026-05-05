from abc import ABC, abstractmethod
from typing import List, Optional

from src.core.entities.deposit import DepositResponse
from src.core.entities.trade import TradeResponse


class IDataSource(ABC):
    """Interface used by API routes to fetch trade-ledger data.

    Implementations may be live gateways, database repositories, or deterministic
    test doubles. Optional live/account methods have safe defaults so routes can
    handle data sources that only provide historical trades and deposits.
    """

    @abstractmethod
    async def get_trades(
        self,
        user: str,
        coin: str,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
    ) -> List[TradeResponse]:
        pass

    @abstractmethod
    async def get_active_users(self, coin: str, start_time: int) -> List[str]:
        pass

    @abstractmethod
    async def get_historical_equity(self, user: str, timestamp: int) -> float:
        pass

    @abstractmethod
    async def get_user_deposits(
        self,
        user: str,
        from_ms: Optional[int] = None,
        to_ms: Optional[int] = None,
    ) -> List[DepositResponse]:
        pass

    async def get_current_position(self, user: str, coin: str) -> Optional[dict]:
        return None

    async def get_account_value(self, user: str) -> float:
        return 0.0

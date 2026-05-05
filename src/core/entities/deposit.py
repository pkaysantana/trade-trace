"""
Deposit entity for TradeTrace.

Tracks user deposits and withdrawals for deposit-adjusted leaderboard views.
"""
from typing import Optional

from pydantic import BaseModel, ConfigDict


class DepositResponse(BaseModel):
    """Represents a single deposit/withdrawal event."""

    timestamp_ms: int
    asset: str
    amount: float
    tx_hash: Optional[str] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "timestamp_ms": 1705000000000,
                "asset": "USDC",
                "amount": 10000.0,
                "tx_hash": "0xabc123...",
            }
        }
    )


class DepositsAggregateResponse(BaseModel):
    """Aggregated deposit data for a user."""

    total_deposits: float
    total_withdrawals: float
    net_transfers: float
    deposit_count: int
    withdrawal_count: int
    deposits: list[DepositResponse]

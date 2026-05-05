from src.core.entities.position import PositionResponse
from src.core.entities.trade import TradeResponse

TARGET_BUILDER = "0x..."  # TODO: make configurable when builder attribution is productized.


def check_taint(current_state: PositionResponse, trade: TradeResponse) -> bool:
    """Return whether a position lifecycle should be considered tainted."""
    if current_state.tainted:
        return True

    signed_size = trade.sz if trade.side == "Long" else -trade.sz
    if trade.builder_id != TARGET_BUILDER:
        if current_state.netSize != 0 or signed_size != 0:
            return True

    return False

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class LiquidityDirection(str, Enum):
    BULLISH = "bullish"
    BEARISH = "bearish"
    NEUTRAL = "neutral"


@dataclass(frozen=True)
class LiquidityAssessment:
    symbol: str
    bid_liquidity: Decimal
    ask_liquidity: Decimal
    imbalance: Decimal
    confidence: Decimal
    direction: LiquidityDirection

    def __post_init__(self) -> None:
        if not self.symbol:
            raise ValueError("symbol must not be empty.")

        if self.bid_liquidity < Decimal("0"):
            raise ValueError("bid_liquidity must be non-negative.")

        if self.ask_liquidity < Decimal("0"):
            raise ValueError("ask_liquidity must be non-negative.")

        if not (Decimal("0") <= self.confidence <= Decimal("1")):
            raise ValueError("confidence must be between 0 and 1.")

        if not (Decimal("-1") <= self.imbalance <= Decimal("1")):
            raise ValueError("imbalance must be between -1 and 1.")

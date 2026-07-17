from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class OnChainDirection(str, Enum):
    BULLISH = "bullish"
    BEARISH = "bearish"
    NEUTRAL = "neutral"


@dataclass(frozen=True)
class OnChainAssessment:
    symbol: str
    exchange_inflow: Decimal
    exchange_outflow: Decimal
    net_flow: Decimal
    confidence: Decimal
    direction: OnChainDirection

    def __post_init__(self) -> None:
        if not self.symbol:
            raise ValueError("symbol must not be empty.")

        if self.exchange_inflow < Decimal("0"):
            raise ValueError(
                "exchange_inflow must be non-negative."
            )

        if self.exchange_outflow < Decimal("0"):
            raise ValueError(
                "exchange_outflow must be non-negative."
            )

        if not (
            Decimal("-1")
            <= self.net_flow
            <= Decimal("1")
        ):
            raise ValueError(
                "net_flow must be between -1 and 1."
            )

        if not (
            Decimal("0")
            <= self.confidence
            <= Decimal("1")
        ):
            raise ValueError(
                "confidence must be between 0 and 1."
            )

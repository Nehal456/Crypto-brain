from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class WhaleDirection(Enum):
    ACCUMULATION = "ACCUMULATION"
    DISTRIBUTION = "DISTRIBUTION"
    NEUTRAL = "NEUTRAL"


@dataclass(frozen=True)
class WhaleAssessment:
    """
    Immutable Whale Intelligence assessment.
    """

    symbol: str

    buy_volume: Decimal
    sell_volume: Decimal

    exchange_inflow: Decimal
    exchange_outflow: Decimal

    whale_score: Decimal
    confidence: Decimal

    direction: WhaleDirection

    def __post_init__(self) -> None:

        if not self.symbol.strip():
            raise ValueError(
                "symbol must not be empty."
            )

        for name, value in (
            ("buy_volume", self.buy_volume),
            ("sell_volume", self.sell_volume),
            ("exchange_inflow", self.exchange_inflow),
            ("exchange_outflow", self.exchange_outflow),
        ):
            if value < Decimal("0"):
                raise ValueError(
                    f"{name} cannot be negative."
                )

        for name, value in (
            ("whale_score", self.whale_score),
            ("confidence", self.confidence),
        ):
            if value < Decimal("0") or value > Decimal("1"):
                raise ValueError(
                    f"{name} must be between 0 and 1."
                )

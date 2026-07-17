from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class FundingDirection(Enum):
    """
    Overall derivatives market direction.
    """

    BULLISH = "BULLISH"
    BEARISH = "BEARISH"
    NEUTRAL = "NEUTRAL"


@dataclass(frozen=True)
class FundingAssessment:
    """
    Immutable funding market assessment produced by the
    Funding Intelligence Engine.
    """

    symbol: str

    funding_rate: Decimal
    open_interest: Decimal
    long_short_ratio: Decimal

    confidence: Decimal

    direction: FundingDirection

    def __post_init__(self) -> None:

        if not self.symbol.strip():
            raise ValueError(
                "symbol must not be empty."
            )

        if self.open_interest < Decimal("0"):
            raise ValueError(
                "open_interest cannot be negative."
            )

        if self.long_short_ratio < Decimal("0"):
            raise ValueError(
                "long_short_ratio cannot be negative."
            )

        if not (
            Decimal("0")
            <= self.confidence
            <= Decimal("1")
        ):
            raise ValueError(
                "confidence must be between 0 and 1."
            )

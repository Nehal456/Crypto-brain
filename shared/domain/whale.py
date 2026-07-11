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
    Immutable assessment produced by the Whale Intelligence Engine.
    """

    symbol: str
    whale_score: Decimal
    confidence: Decimal
    direction: WhaleDirection

    def __post_init__(self) -> None:
        if not self.symbol.strip():
            raise ValueError(
                "symbol must not be empty."
            )

        for name, value in (
            ("whale_score", self.whale_score),
            ("confidence", self.confidence),
        ):
            if value < Decimal("0") or value > Decimal("1"):
                raise ValueError(
                    f"{name} must be between 0 and 1."
                )

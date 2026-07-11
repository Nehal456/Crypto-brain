from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class MarketRegime(Enum):
    TRENDING_BULL = "TRENDING_BULL"
    TRENDING_BEAR = "TRENDING_BEAR"
    RANGE = "RANGE"
    HIGH_VOLATILITY = "HIGH_VOLATILITY"
    PANIC = "PANIC"
    ACCUMULATION = "ACCUMULATION"
    DISTRIBUTION = "DISTRIBUTION"


@dataclass(frozen=True)
class MarketRegimeAssessment:
    symbol: str
    regime: MarketRegime
    confidence: Decimal
    trend_strength: Decimal
    volatility_score: Decimal
    momentum_score: Decimal

    def __post_init__(self) -> None:
        for name, value in (
            ("confidence", self.confidence),
            ("trend_strength", self.trend_strength),
            ("volatility_score", self.volatility_score),
            ("momentum_score", self.momentum_score),
        ):
            if value < Decimal("0") or value > Decimal("1"):
                raise ValueError(
                    f"{name} must be between 0 and 1."
                )

        if not self.symbol.strip():
            raise ValueError(
                "symbol must not be empty."
            )

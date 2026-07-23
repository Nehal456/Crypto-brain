from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class NewsSentiment(str, Enum):
    BULLISH = "bullish"
    BEARISH = "bearish"
    NEUTRAL = "neutral"


class NewsImpact(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass(frozen=True)
class NewsAssessment:
    symbol: str
    source: str
    headline: str
    sentiment: NewsSentiment
    impact: NewsImpact
    confidence: Decimal

    def __post_init__(self) -> None:
        if not self.symbol:
            raise ValueError("symbol must not be empty.")

        if not self.source:
            raise ValueError("source must not be empty.")

        if not self.headline:
            raise ValueError("headline must not be empty.")

        if not (
            Decimal("0")
            <= self.confidence
            <= Decimal("1")
        ):
            raise ValueError(
                "confidence must be between 0 and 1."
            )

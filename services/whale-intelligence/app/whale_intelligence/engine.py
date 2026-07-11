from __future__ import annotations

from decimal import Decimal

from shared.domain.whale import (
    WhaleAssessment,
    WhaleDirection,
)


class WhaleIntelligenceEngine:
    """
    Whale Intelligence Engine v1

    Determines whether large participants appear to be
    accumulating or distributing.
    """

    ACCUMULATION_THRESHOLD = Decimal("0.70")
    DISTRIBUTION_THRESHOLD = Decimal("0.30")

    def assess(
        self,
        *,
        symbol: str,
        buy_volume: Decimal,
        sell_volume: Decimal,
    ) -> WhaleAssessment:

        if not symbol.strip():
            raise ValueError(
                "symbol must not be empty."
            )

        if buy_volume < Decimal("0"):
            raise ValueError(
                "buy_volume cannot be negative."
            )

        if sell_volume < Decimal("0"):
            raise ValueError(
                "sell_volume cannot be negative."
            )

        total = buy_volume + sell_volume

        if total == Decimal("0"):
            score = Decimal("0.50")
        else:
            score = buy_volume / total

        confidence = abs(
            score - Decimal("0.50")
        ) * Decimal("2")

        if score >= self.ACCUMULATION_THRESHOLD:
            direction = WhaleDirection.ACCUMULATION
        elif score <= self.DISTRIBUTION_THRESHOLD:
            direction = WhaleDirection.DISTRIBUTION
        else:
            direction = WhaleDirection.NEUTRAL

        return WhaleAssessment(
            symbol=symbol,
            whale_score=score,
            confidence=confidence,
            direction=direction,
        )

from __future__ import annotations

from decimal import Decimal

from shared.domain.funding import (
    FundingAssessment,
    FundingDirection,
)


class FundingIntelligenceEngine:
    """
    Funding Intelligence Engine

    Analyzes derivatives market sentiment using
    funding rate, open interest and long/short ratio.

    This engine DOES NOT generate trading signals.
    It only produces funding market intelligence.
    """

    POSITIVE_FUNDING = Decimal("0.01")
    NEGATIVE_FUNDING = Decimal("-0.01")

    def assess(
        self,
        *,
        symbol: str,
        funding_rate: Decimal,
        open_interest: Decimal,
        long_short_ratio: Decimal,
    ) -> FundingAssessment:

        if not symbol.strip():
            raise ValueError(
                "symbol must not be empty."
            )

        if open_interest < Decimal("0"):
            raise ValueError(
                "open_interest cannot be negative."
            )

        if long_short_ratio < Decimal("0"):
            raise ValueError(
                "long_short_ratio cannot be negative."
            )

        confidence = min(
            abs(funding_rate) * Decimal("100"),
            Decimal("1"),
        )

        if funding_rate >= self.POSITIVE_FUNDING:
            direction = FundingDirection.BULLISH

        elif funding_rate <= self.NEGATIVE_FUNDING:
            direction = FundingDirection.BEARISH

        else:
            direction = FundingDirection.NEUTRAL

        return FundingAssessment(
            symbol=symbol,
            funding_rate=funding_rate,
            open_interest=open_interest,
            long_short_ratio=long_short_ratio,
            confidence=confidence,
            direction=direction,
        )

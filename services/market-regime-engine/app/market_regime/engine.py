from __future__ import annotations

from decimal import Decimal

from shared.domain.market_regime import (
    MarketRegime,
    MarketRegimeAssessment,
)


class MarketRegimeEngine:
    """
    Deterministic market regime classifier (v1).

    Future versions will incorporate:
    - ATR
    - RSI
    - MACD
    - Funding
    - Open Interest
    - Whale Intelligence

    Version 1 uses only price and volume history.
    """

    def assess(
        self,
        symbol: str,
        price_history: list[Decimal],
        volume_history: list[Decimal],
    ) -> MarketRegimeAssessment:

        if not symbol.strip():
            raise ValueError(
                "symbol must not be empty."
            )

        if len(price_history) < 5:
            raise ValueError(
                "At least 5 price observations are required."
            )

        if len(price_history) != len(volume_history):
            raise ValueError(
                "Price and volume history lengths must match."
            )

        first = price_history[0]
        last = price_history[-1]

        change = (last - first) / first

        absolute_change = abs(change)

        volatility = (
            max(price_history)
            - min(price_history)
        ) / first

        trend_strength = min(
            abs(change) * Decimal("5"),
            Decimal("1"),
        )

        volatility_score = min(
            volatility * Decimal("5"),
            Decimal("1"),
        )

        momentum_score = trend_strength

        if (
            change > Decimal("0.03")
            and volatility_score < Decimal("0.40")
        ):
            regime = MarketRegime.TRENDING_BULL

        elif (
            change < Decimal("-0.03")
            and volatility_score < Decimal("0.40")
        ):
            regime = MarketRegime.TRENDING_BEAR

        elif volatility_score > Decimal("0.80"):

            if change < Decimal("-0.05"):
                regime = MarketRegime.PANIC
            else:
                regime = (
                    MarketRegime.HIGH_VOLATILITY
                )

        else:
            regime = MarketRegime.RANGE

        confidence = max(
            trend_strength,
            volatility_score,
            absolute_change,
        )

        confidence = min(
            confidence,
            Decimal("1"),
        )

        return MarketRegimeAssessment(
            symbol=symbol,
            regime=regime,
            confidence=confidence,
            trend_strength=trend_strength,
            volatility_score=volatility_score,
            momentum_score=momentum_score,
        )

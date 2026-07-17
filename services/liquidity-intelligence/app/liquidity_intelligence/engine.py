from __future__ import annotations

from decimal import Decimal

from shared.domain.liquidity import (
    LiquidityAssessment,
    LiquidityDirection,
)


class LiquidityIntelligenceEngine:
    """
    Evaluates order-book liquidity using bid/ask liquidity
    and produces a normalized assessment.

    Imbalance = (bid - ask) / (bid + ask)

    Positive imbalance  -> Bullish
    Negative imbalance  -> Bearish
    Near zero           -> Neutral
    """

    POSITIVE_THRESHOLD = Decimal("0.20")
    NEGATIVE_THRESHOLD = Decimal("-0.20")

    def assess(
        self,
        *,
        symbol: str,
        bid_liquidity: Decimal,
        ask_liquidity: Decimal,
    ) -> LiquidityAssessment:

        if not symbol:
            raise ValueError("symbol must not be empty.")

        if bid_liquidity < Decimal("0"):
            raise ValueError("bid_liquidity must be non-negative.")

        if ask_liquidity < Decimal("0"):
            raise ValueError("ask_liquidity must be non-negative.")

        total = bid_liquidity + ask_liquidity

        if total == Decimal("0"):
            imbalance = Decimal("0")
            confidence = Decimal("0")
            direction = LiquidityDirection.NEUTRAL
        else:
            imbalance = (bid_liquidity - ask_liquidity) / total
            confidence = abs(imbalance)

            if imbalance >= self.POSITIVE_THRESHOLD:
                direction = LiquidityDirection.BULLISH
            elif imbalance <= self.NEGATIVE_THRESHOLD:
                direction = LiquidityDirection.BEARISH
            else:
                direction = LiquidityDirection.NEUTRAL

        return LiquidityAssessment(
            symbol=symbol,
            bid_liquidity=bid_liquidity,
            ask_liquidity=ask_liquidity,
            imbalance=imbalance,
            confidence=confidence,
            direction=direction,
        )

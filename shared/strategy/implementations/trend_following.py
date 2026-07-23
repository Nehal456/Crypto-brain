from __future__ import annotations

from shared.strategy.base import Strategy
from shared.strategy.models import StrategyRecommendation
from shared.strategy.trend import MarketTrend


class TrendFollowingStrategy(Strategy):

    @property
    def name(self) -> str:
        return "trend_following"

    def evaluate(self, intelligence) -> StrategyRecommendation:
        trend = getattr(intelligence, "trend", MarketTrend.SIDEWAYS)

        if trend == MarketTrend.BULLISH:
            return StrategyRecommendation(
                strategy=self.name,
                action="BUY",
                confidence=0.80,
                reason="Bullish trend detected.",
            )

        if trend == MarketTrend.BEARISH:
            return StrategyRecommendation(
                strategy=self.name,
                action="SELL",
                confidence=0.80,
                reason="Bearish trend detected.",
            )

        return StrategyRecommendation(
            strategy=self.name,
            action="HOLD",
            confidence=0.60,
            reason="Sideways market.",
        )

from __future__ import annotations

from decimal import Decimal

from shared.domain.decision import DecisionAction
from shared.domain.strategy import StrategyAdjustment
from shared.strategy.base import Strategy
from shared.strategy.trend import MarketTrend


class TrendFollowingStrategy(Strategy):

    @property
    def name(self) -> str:
        return "trend_following"

    def evaluate(
        self,
        intelligence,
    ) -> StrategyAdjustment:

        trend = getattr(
            intelligence,
            "trend",
            MarketTrend.SIDEWAYS,
        )

        if trend is MarketTrend.BULLISH:
            return StrategyAdjustment(
                strategy_name=self.name,
                confidence_delta=Decimal("0.10"),
                action_override=DecisionAction.BUY,
                reason="Bullish trend confirmed.",
            )

        if trend is MarketTrend.BEARISH:
            return StrategyAdjustment(
                strategy_name=self.name,
                confidence_delta=Decimal("0.10"),
                action_override=DecisionAction.SELL,
                reason="Bearish trend confirmed.",
            )

        return StrategyAdjustment(
            strategy_name=self.name,
            confidence_delta=Decimal("-0.10"),
            action_override=DecisionAction.HOLD,
            reason="Sideways market.",
        )

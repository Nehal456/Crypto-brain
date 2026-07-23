from __future__ import annotations

from shared.strategy.base import Strategy
from shared.strategy.models import StrategyRecommendation


class HoldStrategy(Strategy):

    @property
    def name(self) -> str:
        return "hold"

    def evaluate(self, intelligence) -> StrategyRecommendation:
        return StrategyRecommendation(
            strategy=self.name,
            action="HOLD",
            confidence=1.0,
            reason="Default strategy.",
            metadata={},
        )

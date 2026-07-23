from __future__ import annotations

from shared.strategy.base import Strategy
from shared.strategy.models import StrategyRecommendation
from shared.strategy.registry import StrategyRegistry


class StrategyEngine:
    """
    Executes the selected trading strategy.
    """

    def __init__(self, registry: StrategyRegistry) -> None:
        self._registry = registry

    def evaluate(
        self,
        strategy_name: str,
        intelligence,
    ) -> StrategyRecommendation:
        strategy: Strategy = self._registry.get(strategy_name)
        return strategy.evaluate(intelligence)

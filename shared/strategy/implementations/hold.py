from __future__ import annotations

from decimal import Decimal

from shared.domain.strategy import StrategyAdjustment
from shared.strategy.base import Strategy


class HoldStrategy(Strategy):

    @property
    def name(self) -> str:
        return "hold"

    def evaluate(
        self,
        intelligence,
    ) -> StrategyAdjustment:

        return StrategyAdjustment(
            strategy_name=self.name,
            confidence_delta=Decimal("0"),
            action_override=None,
            reason="Hold strategy leaves the AI decision unchanged.",
        )

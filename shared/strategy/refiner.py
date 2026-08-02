from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from shared.domain.decision import (
    DecisionAssessment,
)
from shared.domain.strategy import (
    StrategyAdjustment,
)


class DecisionRefiner:
    """
    Applies a strategy adjustment to an AI-generated decision.
    """

    def refine(
        self,
        decision: DecisionAssessment,
        adjustment: StrategyAdjustment,
    ) -> DecisionAssessment:

        confidence = (
            decision.confidence
            + adjustment.confidence_delta
        )

        confidence = max(
            Decimal("0"),
            min(
                Decimal("1"),
                confidence,
            ),
        )

        action = (
            adjustment.action_override
            or decision.action
        )

        return replace(
            decision,
            action=action,
            confidence=confidence,
        )

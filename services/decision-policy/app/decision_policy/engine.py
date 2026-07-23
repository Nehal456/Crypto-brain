from __future__ import annotations

from shared.domain.decision import (
    DecisionAction,
    DecisionAssessment,
)
from shared.domain.policy import DecisionPolicy


class DecisionPolicyEngine:
    """
    Evaluates a DecisionAssessment against a trading policy.
    """

    def evaluate(
        self,
        decision: DecisionAssessment,
        policy: DecisionPolicy,
        *,
        conflict_ratio: float,
    ) -> DecisionAssessment:

        # Confidence threshold
        if decision.confidence < policy.minimum_confidence:
            return DecisionAssessment(
                action=DecisionAction.WAIT,
                confidence=decision.confidence,
                risk=decision.risk,
                supporting_reasons=decision.supporting_reasons,
                opposing_reasons=decision.opposing_reasons,
            )

        # Conflict threshold
        if (
            not policy.allow_conflicting_signals
            and conflict_ratio > float(policy.maximum_risk_score)
        ):
            return DecisionAssessment(
                action=DecisionAction.WAIT,
                confidence=decision.confidence,
                risk=decision.risk,
                supporting_reasons=decision.supporting_reasons,
                opposing_reasons=decision.opposing_reasons,
            )

        return decision

from decimal import Decimal

from shared.domain.decision import (
    DecisionAction,
    DecisionAssessment,
    RiskLevel,
)
from shared.domain.pipeline import TradingPipelineResult
from shared.domain.risk import (
    RiskAssessment,
    RiskDecision,
)


def test_pipeline_result():

    decision = DecisionAssessment(
        action=DecisionAction.BUY,
        confidence=Decimal("0.90"),
        risk=RiskLevel.LOW,
        supporting_reasons=(),
        opposing_reasons=(),
    )

    risk = RiskAssessment(
        decision=RiskDecision.APPROVE,
        position_size=Decimal("100"),
        maximum_loss=Decimal("2"),
        reason="Approved",
    )

    result = TradingPipelineResult(
        approved=True,
        message="Trade approved.",
        decision=decision,
        risk=risk,
    )

    assert result.approved is True
    assert result.message == "Trade approved."
    assert result.decision.action is DecisionAction.BUY
    assert result.risk.decision is RiskDecision.APPROVE

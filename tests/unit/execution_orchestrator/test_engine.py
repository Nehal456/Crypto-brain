from datetime import datetime, timezone
from decimal import Decimal

from execution_orchestrator.engine import ExecutionOrchestrator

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


def test_submit_approved_trade() -> None:

    orchestrator = ExecutionOrchestrator()

    decision = DecisionAssessment(
        action=DecisionAction.BUY,
        confidence=Decimal("0.95"),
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

    pipeline = TradingPipelineResult(
        approved=True,
        message="Approved",
        decision=decision,
        risk=risk,
    )

    order = orchestrator.submit(
        pipeline_result=pipeline,
        symbol="BTCUSDT",
        quantity=Decimal("1"),
        reservation_id="reservation-001",
        position_id="position-001",
    )

    assert order.symbol == "BTCUSDT"
    assert order.requested_quantity == Decimal("1")


def test_reject_unapproved_trade() -> None:

    orchestrator = ExecutionOrchestrator()

    pipeline = TradingPipelineResult(
        approved=False,
        message="Rejected",
    )

    try:
        orchestrator.submit(
            pipeline_result=pipeline,
            symbol="BTCUSDT",
            quantity=Decimal("1"),
            reservation_id="reservation-001",
            position_id="position-001",
        )
    except ValueError as exc:
        assert "approved" in str(exc).lower()
    else:
        raise AssertionError(
            "Expected ValueError."
        )

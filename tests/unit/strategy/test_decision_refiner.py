from decimal import Decimal

from shared.domain.decision import (
    DecisionAction,
    DecisionAssessment,
    RiskLevel,
)
from shared.domain.strategy import StrategyAdjustment
from shared.strategy.refiner import DecisionRefiner


def create_decision() -> DecisionAssessment:
    return DecisionAssessment(
        action=DecisionAction.BUY,
        confidence=Decimal("0.70"),
        risk=RiskLevel.LOW,
    )


def test_increase_confidence():
    refiner = DecisionRefiner()

    result = refiner.refine(
        create_decision(),
        StrategyAdjustment(
            strategy_name="trend",
            confidence_delta=Decimal("0.10"),
        ),
    )

    assert result.confidence == Decimal("0.80")
    assert result.action is DecisionAction.BUY


def test_override_action():
    refiner = DecisionRefiner()

    result = refiner.refine(
        create_decision(),
        StrategyAdjustment(
            strategy_name="trend",
            action_override=DecisionAction.HOLD,
        ),
    )

    assert result.action is DecisionAction.HOLD


def test_confidence_is_clamped():
    refiner = DecisionRefiner()

    result = refiner.refine(
        create_decision(),
        StrategyAdjustment(
            strategy_name="trend",
            confidence_delta=Decimal("1"),
        ),
    )

    assert result.confidence == Decimal("1")

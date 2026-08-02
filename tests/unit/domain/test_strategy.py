from decimal import Decimal

import pytest

from shared.domain.decision import DecisionAction
from shared.domain.strategy import StrategyAdjustment


def test_create_strategy_adjustment():
    adjustment = StrategyAdjustment(
        strategy_name="trend_following",
        confidence_delta=Decimal("0.10"),
        action_override=DecisionAction.BUY,
        reason="Bull trend confirmed.",
    )

    assert adjustment.strategy_name == "trend_following"
    assert adjustment.confidence_delta == Decimal("0.10")
    assert adjustment.action_override is DecisionAction.BUY


def test_strategy_name_required():
    with pytest.raises(ValueError):
        StrategyAdjustment(
            strategy_name="",
        )


def test_confidence_range():
    with pytest.raises(ValueError):
        StrategyAdjustment(
            strategy_name="hold",
            confidence_delta=Decimal("2"),
        )

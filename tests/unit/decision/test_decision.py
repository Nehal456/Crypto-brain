from decimal import Decimal

import pytest

from shared.domain.decision import (
    DecisionAction,
    DecisionAssessment,
    DecisionReason,
    RiskLevel,
)


def test_valid_decision():
    reason = DecisionReason(
        source="News",
        message="ETF approval",
        weight=Decimal("0.80"),
    )

    decision = DecisionAssessment(
        action=DecisionAction.BUY,
        confidence=Decimal("0.91"),
        risk=RiskLevel.LOW,
        supporting_reasons=(reason,),
    )

    assert decision.action is DecisionAction.BUY
    assert decision.confidence == Decimal("0.91")
    assert len(decision.supporting_reasons) == 1


def test_invalid_confidence():
    with pytest.raises(ValueError):
        DecisionAssessment(
            action=DecisionAction.BUY,
            confidence=Decimal("1.20"),
            risk=RiskLevel.LOW,
        )


def test_invalid_reason_weight():
    with pytest.raises(ValueError):
        DecisionReason(
            source="News",
            message="ETF",
            weight=Decimal("-0.10"),
        )


def test_empty_source():
    with pytest.raises(ValueError):
        DecisionReason(
            source="",
            message="Reason",
            weight=Decimal("0.50"),
        )


def test_empty_message():
    with pytest.raises(ValueError):
        DecisionReason(
            source="News",
            message="",
            weight=Decimal("0.50"),
        )

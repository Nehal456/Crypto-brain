from decimal import Decimal

from risk_engine.engine import RiskEngine
from shared.domain.account import TradingAccount
from shared.domain.decision import (
    DecisionAction,
    DecisionAssessment,
    RiskLevel,
)
from shared.domain.risk import RiskDecision


def account(
    balance="10000",
    margin="5000",
    positions=0,
):
    return TradingAccount(
        balance=Decimal(balance),
        equity=Decimal(balance),
        available_margin=Decimal(margin),
        open_positions=positions,
    )


def decision(action, confidence="0.90"):
    return DecisionAssessment(
        action=action,
        confidence=Decimal(confidence),
        risk=RiskLevel.LOW,
    )


def test_wait_rejected():
    result = RiskEngine().assess(
        account(),
        decision(DecisionAction.WAIT),
    )

    assert result.decision is RiskDecision.REJECT


def test_margin_rejected():
    result = RiskEngine().assess(
        account(margin="0"),
        decision(DecisionAction.BUY),
    )

    assert result.decision is RiskDecision.REJECT


def test_position_limit():
    result = RiskEngine().assess(
        account(positions=5),
        decision(DecisionAction.BUY),
    )

    assert result.decision is RiskDecision.REJECT


def test_trade_approved():
    result = RiskEngine().assess(
        account(),
        decision(DecisionAction.BUY),
    )

    assert result.decision is RiskDecision.APPROVE
    assert result.position_size == Decimal("200.00")

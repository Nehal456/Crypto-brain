from decimal import Decimal

from shared.domain.account import TradingAccount
from shared.domain.decision import (
    DecisionAction,
    DecisionAssessment,
    RiskLevel,
)
from shared.domain.portfolio import Portfolio
from risk_engine.engine import RiskEngine
from portfolio_risk.engine import PortfolioRiskEngine
from trade_coordinator.engine import TradeCoordinator


def test_complete_trade_pipeline():
    account = TradingAccount(
        balance=Decimal("10000"),
        equity=Decimal("10000"),
        available_margin=Decimal("8000"),
        open_positions=1,
    )

    portfolio = Portfolio(
        total_equity=Decimal("10000"),
        used_margin=Decimal("1000"),
        unrealized_pnl=Decimal("0"),
        open_positions=1,
        total_exposure=Decimal("0.20"),
    )

    decision = DecisionAssessment(
        action=DecisionAction.BUY,
        confidence=Decimal("0.95"),
        risk=RiskLevel.LOW,
    )

    risk = RiskEngine().assess(account, decision)

    portfolio_ok, _ = PortfolioRiskEngine().validate(portfolio)

    approved, reason = TradeCoordinator().evaluate(
        decision,
        risk,
        portfolio_ok,
    )

    assert approved is True
    assert reason == "Trade approved."

from decimal import Decimal

from portfolio_risk.engine import PortfolioRiskEngine
from shared.domain.portfolio import Portfolio


def portfolio(
    exposure="0.50",
    positions=5,
):
    return Portfolio(
        total_equity=Decimal("10000"),
        used_margin=Decimal("2000"),
        unrealized_pnl=Decimal("0"),
        open_positions=positions,
        total_exposure=Decimal(exposure),
    )


def test_valid_portfolio():
    ok, reason = PortfolioRiskEngine().validate(
        portfolio()
    )

    assert ok is True
    assert reason == "Portfolio validation passed."


def test_exposure_limit():
    ok, reason = PortfolioRiskEngine().validate(
        portfolio(exposure="0.90")
    )

    assert ok is False
    assert reason == "Portfolio exposure exceeded."


def test_position_limit():
    ok, reason = PortfolioRiskEngine().validate(
        portfolio(positions=10)
    )

    assert ok is False
    assert reason == "Maximum portfolio positions reached."

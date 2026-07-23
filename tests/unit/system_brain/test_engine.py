from datetime import datetime, timezone
from decimal import Decimal

from system_brain.engine import SystemBrain

from shared.domain.account import TradingAccount
from shared.domain.market import PriceTick
from shared.domain.pipeline import TradingPipelineRequest
from shared.domain.portfolio import Portfolio


def create_request() -> TradingPipelineRequest:
    return TradingPipelineRequest(
        tick=PriceTick(
            symbol="BTCUSDT",
            price=Decimal("100000"),
            timestamp=datetime.now(timezone.utc),
            source="unit-test",
        ),
        account=TradingAccount(
            balance=Decimal("10000"),
            equity=Decimal("10000"),
            available_margin=Decimal("8000"),
            open_positions=0,
        ),
        portfolio=Portfolio(
            total_equity=Decimal("10000"),
            used_margin=Decimal("1000"),
            unrealized_pnl=Decimal("0"),
            open_positions=0,
            total_exposure=Decimal("0.20"),
        ),
    )


def test_pipeline_initializes() -> None:

    result = SystemBrain().process(
        create_request(),
    )

    assert result.success is True
    assert result.stage == "system-brain"


def test_pipeline_returns_decision() -> None:

    result = SystemBrain().process(
        create_request(),
    )

    assert result.decision is not None


def test_pipeline_returns_risk() -> None:

    result = SystemBrain().process(
        create_request(),
    )

    assert result.risk is not None


def test_pipeline_returns_message() -> None:

    result = SystemBrain().process(
        create_request(),
    )

    assert isinstance(
        result.message,
        str,
    )

    assert result.message != ""


def test_pipeline_returns_approval_flag() -> None:

    result = SystemBrain().process(
        create_request(),
    )

    assert isinstance(
        result.approved,
        bool,
    )

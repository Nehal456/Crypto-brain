from decimal import Decimal

from shared.domain.strategy import StrategyAdjustment
from shared.strategy.implementations.hold import HoldStrategy
from shared.strategy.registry import StrategyRegistry


def test_register_strategy() -> None:
    registry = StrategyRegistry()

    registry.register(HoldStrategy())

    assert registry.names() == ["hold"]


def test_get_strategy() -> None:
    registry = StrategyRegistry()

    strategy = HoldStrategy()

    registry.register(strategy)

    assert registry.get("hold") is strategy


def test_hold_strategy_returns_adjustment() -> None:
    strategy = HoldStrategy()

    adjustment = strategy.evaluate(None)

    assert isinstance(
        adjustment,
        StrategyAdjustment,
    )

    assert adjustment.strategy_name == "hold"

    assert adjustment.confidence_delta == Decimal("0")

    assert adjustment.action_override is None

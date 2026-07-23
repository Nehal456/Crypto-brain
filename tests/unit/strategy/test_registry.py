from shared.strategy.implementations.hold import HoldStrategy
from shared.strategy.models import StrategyRecommendation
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


def test_hold_strategy_returns_recommendation() -> None:
    strategy = HoldStrategy()

    recommendation = strategy.evaluate(None)

    assert isinstance(recommendation, StrategyRecommendation)
    assert recommendation.strategy == "hold"
    assert recommendation.action == "HOLD"
    assert recommendation.confidence == 1.0

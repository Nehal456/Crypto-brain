from dataclasses import dataclass

from shared.strategy.engine import StrategyEngine
from shared.strategy.implementations.hold import HoldStrategy
from shared.strategy.implementations.trend_following import (
    TrendFollowingStrategy,
)
from shared.strategy.registry import StrategyRegistry
from shared.strategy.trend import MarketTrend


@dataclass
class FakeIntelligence:
    trend: MarketTrend


def build_engine() -> StrategyEngine:
    registry = StrategyRegistry()
    registry.register(HoldStrategy())
    registry.register(TrendFollowingStrategy())
    return StrategyEngine(registry)


def test_execute_hold_strategy():
    engine = build_engine()

    result = engine.evaluate(
        "hold",
        FakeIntelligence(MarketTrend.BULLISH),
    )

    assert result.action == "HOLD"


def test_execute_trend_strategy():
    engine = build_engine()

    result = engine.evaluate(
        "trend_following",
        FakeIntelligence(MarketTrend.BULLISH),
    )

    assert result.action == "BUY"

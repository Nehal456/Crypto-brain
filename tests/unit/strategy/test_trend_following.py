from dataclasses import dataclass
from decimal import Decimal

from shared.domain.decision import DecisionAction
from shared.domain.strategy import StrategyAdjustment
from shared.strategy.implementations.trend_following import (
    TrendFollowingStrategy,
)
from shared.strategy.trend import MarketTrend


@dataclass
class FakeIntelligence:
    trend: MarketTrend


def test_buy_adjustment():
    strategy = TrendFollowingStrategy()

    result = strategy.evaluate(
        FakeIntelligence(MarketTrend.BULLISH)
    )

    assert isinstance(result, StrategyAdjustment)
    assert result.action_override is DecisionAction.BUY
    assert result.confidence_delta == Decimal("0.10")


def test_sell_adjustment():
    strategy = TrendFollowingStrategy()

    result = strategy.evaluate(
        FakeIntelligence(MarketTrend.BEARISH)
    )

    assert result.action_override is DecisionAction.SELL


def test_hold_adjustment():
    strategy = TrendFollowingStrategy()

    result = strategy.evaluate(
        FakeIntelligence(MarketTrend.SIDEWAYS)
    )

    assert result.action_override is DecisionAction.HOLD

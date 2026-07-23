from dataclasses import dataclass

from shared.strategy.implementations.trend_following import (
    TrendFollowingStrategy,
)
from shared.strategy.trend import MarketTrend


@dataclass
class FakeIntelligence:
    trend: MarketTrend


def test_buy_signal():
    strategy = TrendFollowingStrategy()

    result = strategy.evaluate(
        FakeIntelligence(MarketTrend.BULLISH)
    )

    assert result.action == "BUY"


def test_sell_signal():
    strategy = TrendFollowingStrategy()

    result = strategy.evaluate(
        FakeIntelligence(MarketTrend.BEARISH)
    )

    assert result.action == "SELL"


def test_hold_signal():
    strategy = TrendFollowingStrategy()

    result = strategy.evaluate(
        FakeIntelligence(MarketTrend.SIDEWAYS)
    )

    assert result.action == "HOLD"

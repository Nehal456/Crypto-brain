from decimal import Decimal

import pytest

from liquidity_intelligence.engine import (
    LiquidityIntelligenceEngine,
)
from shared.domain.liquidity import (
    LiquidityDirection,
)


def test_bullish_liquidity():
    engine = LiquidityIntelligenceEngine()

    assessment = engine.assess(
        symbol="BTCUSDT",
        bid_liquidity=Decimal("900"),
        ask_liquidity=Decimal("100"),
    )

    assert assessment.direction is LiquidityDirection.BULLISH
    assert assessment.confidence == Decimal("0.8")


def test_bearish_liquidity():
    engine = LiquidityIntelligenceEngine()

    assessment = engine.assess(
        symbol="BTCUSDT",
        bid_liquidity=Decimal("100"),
        ask_liquidity=Decimal("900"),
    )

    assert assessment.direction is LiquidityDirection.BEARISH
    assert assessment.confidence == Decimal("0.8")


def test_neutral_liquidity():
    engine = LiquidityIntelligenceEngine()

    assessment = engine.assess(
        symbol="BTCUSDT",
        bid_liquidity=Decimal("500"),
        ask_liquidity=Decimal("500"),
    )

    assert assessment.direction is LiquidityDirection.NEUTRAL
    assert assessment.confidence == Decimal("0")


def test_zero_liquidity():
    engine = LiquidityIntelligenceEngine()

    assessment = engine.assess(
        symbol="BTCUSDT",
        bid_liquidity=Decimal("0"),
        ask_liquidity=Decimal("0"),
    )

    assert assessment.direction is LiquidityDirection.NEUTRAL
    assert assessment.confidence == Decimal("0")


@pytest.mark.parametrize(
    "bid,ask",
    [
        (Decimal("-1"), Decimal("100")),
        (Decimal("100"), Decimal("-1")),
    ],
)
def test_negative_liquidity_raises(
    bid,
    ask,
):
    engine = LiquidityIntelligenceEngine()

    with pytest.raises(ValueError):
        engine.assess(
            symbol="BTCUSDT",
            bid_liquidity=bid,
            ask_liquidity=ask,
        )


def test_empty_symbol():
    engine = LiquidityIntelligenceEngine()

    with pytest.raises(ValueError):
        engine.assess(
            symbol="",
            bid_liquidity=Decimal("100"),
            ask_liquidity=Decimal("100"),
        )

from decimal import Decimal

import pytest

from onchain_intelligence.engine import (
    OnChainIntelligenceEngine,
)
from shared.domain.onchain import (
    OnChainDirection,
)


def test_bullish_onchain():
    engine = OnChainIntelligenceEngine()

    assessment = engine.assess(
        symbol="BTCUSDT",
        exchange_inflow=Decimal("100"),
        exchange_outflow=Decimal("900"),
    )

    assert assessment.direction is OnChainDirection.BULLISH
    assert assessment.confidence == Decimal("0.8")


def test_bearish_onchain():
    engine = OnChainIntelligenceEngine()

    assessment = engine.assess(
        symbol="BTCUSDT",
        exchange_inflow=Decimal("900"),
        exchange_outflow=Decimal("100"),
    )

    assert assessment.direction is OnChainDirection.BEARISH
    assert assessment.confidence == Decimal("0.8")


def test_neutral_onchain():
    engine = OnChainIntelligenceEngine()

    assessment = engine.assess(
        symbol="BTCUSDT",
        exchange_inflow=Decimal("500"),
        exchange_outflow=Decimal("500"),
    )

    assert assessment.direction is OnChainDirection.NEUTRAL
    assert assessment.confidence == Decimal("0")


def test_zero_flow():
    engine = OnChainIntelligenceEngine()

    assessment = engine.assess(
        symbol="BTCUSDT",
        exchange_inflow=Decimal("0"),
        exchange_outflow=Decimal("0"),
    )

    assert assessment.direction is OnChainDirection.NEUTRAL
    assert assessment.confidence == Decimal("0")


@pytest.mark.parametrize(
    "inflow,outflow",
    [
        (Decimal("-1"), Decimal("100")),
        (Decimal("100"), Decimal("-1")),
    ],
)
def test_negative_values_raise(
    inflow,
    outflow,
):
    engine = OnChainIntelligenceEngine()

    with pytest.raises(ValueError):
        engine.assess(
            symbol="BTCUSDT",
            exchange_inflow=inflow,
            exchange_outflow=outflow,
        )


def test_empty_symbol():
    engine = OnChainIntelligenceEngine()

    with pytest.raises(ValueError):
        engine.assess(
            symbol="",
            exchange_inflow=Decimal("100"),
            exchange_outflow=Decimal("100"),
        )

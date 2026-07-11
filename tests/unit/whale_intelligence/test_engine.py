from decimal import Decimal

import pytest

from whale_intelligence.engine import WhaleIntelligenceEngine
from shared.domain.whale import WhaleDirection


def test_accumulation_detected():
    engine = WhaleIntelligenceEngine()

    result = engine.assess(
        symbol="BTC/USDT",
        buy_volume=Decimal("80"),
        sell_volume=Decimal("20"),
    )

    assert result.direction is WhaleDirection.ACCUMULATION


def test_distribution_detected():
    engine = WhaleIntelligenceEngine()

    result = engine.assess(
        symbol="BTC/USDT",
        buy_volume=Decimal("20"),
        sell_volume=Decimal("80"),
    )

    assert result.direction is WhaleDirection.DISTRIBUTION


def test_neutral_detected():
    engine = WhaleIntelligenceEngine()

    result = engine.assess(
        symbol="BTC/USDT",
        buy_volume=Decimal("50"),
        sell_volume=Decimal("50"),
    )

    assert result.direction is WhaleDirection.NEUTRAL


def test_zero_volume_is_neutral():
    engine = WhaleIntelligenceEngine()

    result = engine.assess(
        symbol="BTC/USDT",
        buy_volume=Decimal("0"),
        sell_volume=Decimal("0"),
    )

    assert result.whale_score == Decimal("0.50")


def test_negative_buy_volume_rejected():
    engine = WhaleIntelligenceEngine()

    with pytest.raises(ValueError):
        engine.assess(
            symbol="BTC/USDT",
            buy_volume=Decimal("-1"),
            sell_volume=Decimal("1"),
        )


def test_negative_sell_volume_rejected():
    engine = WhaleIntelligenceEngine()

    with pytest.raises(ValueError):
        engine.assess(
            symbol="BTC/USDT",
            buy_volume=Decimal("1"),
            sell_volume=Decimal("-1"),
        )


def test_empty_symbol_rejected():
    engine = WhaleIntelligenceEngine()

    with pytest.raises(ValueError):
        engine.assess(
            symbol="",
            buy_volume=Decimal("1"),
            sell_volume=Decimal("1"),
        )

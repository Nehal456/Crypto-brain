from decimal import Decimal

import pytest

from market_regime.engine import MarketRegimeEngine
from shared.domain.market_regime import MarketRegime


def d(values):
    return [Decimal(str(v)) for v in values]


def test_trending_bull():
    engine = MarketRegimeEngine()

    result = engine.assess(
        symbol="BTC/USDT",
        price_history=d([100, 101, 102, 103, 104]),
        volume_history=d([10, 10, 10, 10, 10]),
    )

    assert result.regime is MarketRegime.TRENDING_BULL


def test_trending_bear():
    engine = MarketRegimeEngine()

    result = engine.assess(
        symbol="BTC/USDT",
        price_history=d([100, 99, 98, 97, 96]),
        volume_history=d([10, 10, 10, 10, 10]),
    )

    assert result.regime is MarketRegime.TRENDING_BEAR


def test_range():
    engine = MarketRegimeEngine()

    result = engine.assess(
        symbol="BTC/USDT",
        price_history=d([100, 100.2, 99.9, 100.1, 100]),
        volume_history=d([10, 10, 10, 10, 10]),
    )

    assert result.regime is MarketRegime.RANGE


def test_high_volatility():
    engine = MarketRegimeEngine()

    result = engine.assess(
        symbol="BTC/USDT",
        price_history=d([100, 120, 90, 118, 110]),
        volume_history=d([10, 10, 10, 10, 10]),
    )

    assert result.regime is MarketRegime.HIGH_VOLATILITY


def test_panic():
    engine = MarketRegimeEngine()

    result = engine.assess(
        symbol="BTC/USDT",
        price_history=d([100, 95, 90, 85, 80]),
        volume_history=d([10, 10, 10, 10, 10]),
    )

    assert result.regime is MarketRegime.PANIC


def test_empty_symbol_rejected():
    engine = MarketRegimeEngine()

    with pytest.raises(ValueError):
        engine.assess(
            "",
            d([1, 2, 3, 4, 5]),
            d([1, 1, 1, 1, 1]),
        )


def test_short_history_rejected():
    engine = MarketRegimeEngine()

    with pytest.raises(ValueError):
        engine.assess(
            "BTC",
            d([1, 2, 3]),
            d([1, 1, 1]),
        )


def test_length_mismatch_rejected():
    engine = MarketRegimeEngine()

    with pytest.raises(ValueError):
        engine.assess(
            "BTC",
            d([1, 2, 3, 4, 5]),
            d([1, 2]),
        )


def test_confidence_between_zero_and_one():
    engine = MarketRegimeEngine()

    result = engine.assess(
        "BTC",
        d([100, 101, 102, 103, 104]),
        d([10, 10, 10, 10, 10]),
    )

    assert Decimal("0") <= result.confidence <= Decimal("1")

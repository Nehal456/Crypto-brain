from decimal import Decimal

import pytest

from funding_intelligence.engine import (
    FundingIntelligenceEngine,
)
from shared.domain.funding import (
    FundingDirection,
)


def test_bullish_funding_detected():
    engine = FundingIntelligenceEngine()

    result = engine.assess(
        symbol="BTC/USDT",
        funding_rate=Decimal("0.02"),
        open_interest=Decimal("1000000"),
        long_short_ratio=Decimal("1.40"),
    )

    assert result.direction is FundingDirection.BULLISH


def test_bearish_funding_detected():
    engine = FundingIntelligenceEngine()

    result = engine.assess(
        symbol="BTC/USDT",
        funding_rate=Decimal("-0.02"),
        open_interest=Decimal("1000000"),
        long_short_ratio=Decimal("0.70"),
    )

    assert result.direction is FundingDirection.BEARISH


def test_neutral_funding_detected():
    engine = FundingIntelligenceEngine()

    result = engine.assess(
        symbol="BTC/USDT",
        funding_rate=Decimal("0.0005"),
        open_interest=Decimal("1000000"),
        long_short_ratio=Decimal("1.00"),
    )

    assert result.direction is FundingDirection.NEUTRAL


def test_zero_open_interest_allowed():
    engine = FundingIntelligenceEngine()

    result = engine.assess(
        symbol="BTC/USDT",
        funding_rate=Decimal("0"),
        open_interest=Decimal("0"),
        long_short_ratio=Decimal("1"),
    )

    assert result.open_interest == Decimal("0")


def test_negative_open_interest_rejected():
    engine = FundingIntelligenceEngine()

    with pytest.raises(ValueError):
        engine.assess(
            symbol="BTC/USDT",
            funding_rate=Decimal("0"),
            open_interest=Decimal("-1"),
            long_short_ratio=Decimal("1"),
        )


def test_negative_long_short_ratio_rejected():
    engine = FundingIntelligenceEngine()

    with pytest.raises(ValueError):
        engine.assess(
            symbol="BTC/USDT",
            funding_rate=Decimal("0"),
            open_interest=Decimal("100"),
            long_short_ratio=Decimal("-1"),
        )


def test_empty_symbol_rejected():
    engine = FundingIntelligenceEngine()

    with pytest.raises(ValueError):
        engine.assess(
            symbol="",
            funding_rate=Decimal("0"),
            open_interest=Decimal("100"),
            long_short_ratio=Decimal("1"),
        )

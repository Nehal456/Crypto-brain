from decimal import Decimal

import pytest

from news_intelligence.engine import NewsIntelligenceEngine
from shared.domain.news import NewsImpact, NewsSentiment


def test_bullish_news():
    engine = NewsIntelligenceEngine()

    result = engine.assess(
        symbol="BTCUSDT",
        source="Reuters",
        headline="Bitcoin ETF approval boosts market confidence",
    )

    assert result.sentiment is NewsSentiment.BULLISH
    assert result.impact is NewsImpact.HIGH
    assert result.confidence == Decimal("0.80")


def test_bearish_news():
    engine = NewsIntelligenceEngine()

    result = engine.assess(
        symbol="BTCUSDT",
        source="Reuters",
        headline="Major exchange suffers hack",
    )

    assert result.sentiment is NewsSentiment.BEARISH
    assert result.confidence == Decimal("0.80")


def test_neutral_news():
    engine = NewsIntelligenceEngine()

    result = engine.assess(
        symbol="BTCUSDT",
        source="Reuters",
        headline="Bitcoin trades sideways during weekend session",
    )

    assert result.sentiment is NewsSentiment.NEUTRAL
    assert result.confidence == Decimal("0.50")


@pytest.mark.parametrize(
    "symbol,source,headline",
    [
        ("", "Reuters", "Headline"),
        ("BTCUSDT", "", "Headline"),
        ("BTCUSDT", "Reuters", ""),
    ],
)
def test_invalid_inputs(symbol, source, headline):
    engine = NewsIntelligenceEngine()

    with pytest.raises(ValueError):
        engine.assess(
            symbol=symbol,
            source=source,
            headline=headline,
        )

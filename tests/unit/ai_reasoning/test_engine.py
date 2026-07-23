from decimal import Decimal

from ai_reasoning.engine import AIReasoningEngine
from shared.domain.decision import DecisionAction
from shared.domain.news import (
    NewsAssessment,
    NewsImpact,
    NewsSentiment,
)
from shared.intelligence.snapshot import IntelligenceSnapshot


def test_buy_from_bullish_news():

    news = NewsAssessment(
        symbol="BTCUSDT",
        source="Reuters",
        headline="ETF approved",
        sentiment=NewsSentiment.BULLISH,
        impact=NewsImpact.HIGH,
        confidence=Decimal("0.90"),
    )

    snapshot = IntelligenceSnapshot(news=news)

    result = AIReasoningEngine().assess(snapshot)

    assert result.action is DecisionAction.BUY


def test_sell_from_bearish_news():

    news = NewsAssessment(
        symbol="BTCUSDT",
        source="Reuters",
        headline="Exchange hacked",
        sentiment=NewsSentiment.BEARISH,
        impact=NewsImpact.HIGH,
        confidence=Decimal("0.90"),
    )

    snapshot = IntelligenceSnapshot(news=news)

    result = AIReasoningEngine().assess(snapshot)

    assert result.action is DecisionAction.SELL


def test_wait_without_evidence():

    snapshot = IntelligenceSnapshot()

    result = AIReasoningEngine().assess(snapshot)

    assert result.action is DecisionAction.WAIT

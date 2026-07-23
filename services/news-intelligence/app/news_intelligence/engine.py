from __future__ import annotations

from decimal import Decimal

from shared.domain.news import (
    NewsAssessment,
    NewsImpact,
    NewsSentiment,
)


class NewsIntelligenceEngine:
    """
    Rule-based News Intelligence Engine.

    This is intentionally deterministic.

    Later this engine can be upgraded to use
    LLMs or NLP models without changing the
    domain model.
    """

    POSITIVE_KEYWORDS = (
        "approval",
        "approved",
        "partnership",
        "launch",
        "listing",
        "adoption",
        "upgrade",
        "growth",
        "record",
    )

    NEGATIVE_KEYWORDS = (
        "hack",
        "lawsuit",
        "ban",
        "fraud",
        "bankruptcy",
        "exploit",
        "attack",
        "investigation",
    )

    HIGH_IMPACT_KEYWORDS = (
        "etf",
        "sec",
        "federal reserve",
        "interest rate",
        "binance",
        "blackrock",
    )

    def assess(
        self,
        *,
        symbol: str,
        source: str,
        headline: str,
    ) -> NewsAssessment:

        if not symbol:
            raise ValueError("symbol must not be empty.")

        if not source:
            raise ValueError("source must not be empty.")

        if not headline:
            raise ValueError("headline must not be empty.")

        text = headline.lower()

        sentiment = NewsSentiment.NEUTRAL
        confidence = Decimal("0.50")

        if any(word in text for word in self.POSITIVE_KEYWORDS):
            sentiment = NewsSentiment.BULLISH
            confidence = Decimal("0.80")

        if any(word in text for word in self.NEGATIVE_KEYWORDS):
            sentiment = NewsSentiment.BEARISH
            confidence = Decimal("0.80")

        impact = NewsImpact.MEDIUM

        if any(word in text for word in self.HIGH_IMPACT_KEYWORDS):
            impact = NewsImpact.HIGH
        elif len(text) < 40:
            impact = NewsImpact.LOW

        return NewsAssessment(
            symbol=symbol,
            source=source,
            headline=headline,
            sentiment=sentiment,
            impact=impact,
            confidence=confidence,
        )

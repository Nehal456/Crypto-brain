from __future__ import annotations

from enum import Enum


class MarketTrend(str, Enum):
    BULLISH = "bullish"
    BEARISH = "bearish"
    SIDEWAYS = "sideways"

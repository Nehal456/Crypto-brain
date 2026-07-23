from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class StrategyRecommendation:
    """
    Result produced by a trading strategy.
    """

    strategy: str
    action: str
    confidence: float
    reason: str
    metadata: dict[str, Any] | None = None

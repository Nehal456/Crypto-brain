from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum


class DecisionAction(str, Enum):
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"
    WAIT = "wait"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass(frozen=True)
class DecisionReason:
    source: str
    message: str
    weight: Decimal

    def __post_init__(self) -> None:
        if not self.source:
            raise ValueError("source must not be empty.")

        if not self.message:
            raise ValueError("message must not be empty.")

        if not (Decimal("0") <= self.weight <= Decimal("1")):
            raise ValueError("weight must be between 0 and 1.")


@dataclass(frozen=True)
class DecisionAssessment:
    action: DecisionAction
    confidence: Decimal
    risk: RiskLevel
    supporting_reasons: tuple[DecisionReason, ...] = field(default_factory=tuple)
    opposing_reasons: tuple[DecisionReason, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if not (Decimal("0") <= self.confidence <= Decimal("1")):
            raise ValueError(
                "confidence must be between 0 and 1."
            )

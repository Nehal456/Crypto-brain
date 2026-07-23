from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class PolicyMode(str, Enum):
    CONSERVATIVE = "conservative"
    BALANCED = "balanced"
    AGGRESSIVE = "aggressive"


@dataclass(frozen=True)
class DecisionPolicy:

    mode: PolicyMode

    minimum_confidence: Decimal

    maximum_risk_score: Decimal

    allow_conflicting_signals: bool

    def __post_init__(self):

        if not (
            Decimal("0")
            <= self.minimum_confidence
            <= Decimal("1")
        ):
            raise ValueError(
                "minimum_confidence must be between 0 and 1."
            )

        if not (
            Decimal("0")
            <= self.maximum_risk_score
            <= Decimal("1")
        ):
            raise ValueError(
                "maximum_risk_score must be between 0 and 1."
            )

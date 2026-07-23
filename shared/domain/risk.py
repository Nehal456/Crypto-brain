from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class RiskDecision(str, Enum):
    APPROVE = "approve"
    REJECT = "reject"
    REDUCE = "reduce"


@dataclass(frozen=True)
class RiskAssessment:
    decision: RiskDecision
    position_size: Decimal
    maximum_loss: Decimal
    reason: str

    def __post_init__(self) -> None:
        if self.position_size < Decimal("0"):
            raise ValueError("position_size must be non-negative.")

        if self.maximum_loss < Decimal("0"):
            raise ValueError("maximum_loss must be non-negative.")

        if not self.reason:
            raise ValueError("reason must not be empty.")

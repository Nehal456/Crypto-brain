from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from shared.domain.decision import DecisionAction


@dataclass(frozen=True, slots=True)
class StrategyAdjustment:
    """
    Refinement produced by a trading strategy.

    Strategies do not create decisions from scratch.
    Instead, they refine the AI-generated decision.
    """

    strategy_name: str

    confidence_delta: Decimal = Decimal("0")

    action_override: DecisionAction | None = None

    reason: str = ""

    def __post_init__(self) -> None:
        if not self.strategy_name.strip():
            raise ValueError(
                "strategy_name cannot be empty."
            )

        if (
            self.confidence_delta < Decimal("-1")
            or self.confidence_delta > Decimal("1")
        ):
            raise ValueError(
                "confidence_delta must be between -1 and 1."
            )

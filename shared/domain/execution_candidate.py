from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from shared.domain.decision import DecisionAction


@dataclass(frozen=True, slots=True)
class ExecutionCandidate:
    """
    Trade approved by the pipeline and ready for execution.
    """

    reservation_id: str

    position_id: str

    symbol: str

    action: DecisionAction

    quantity: Decimal

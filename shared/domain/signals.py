from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from shared.domain.enums import (
    ExitReason,
    SignalPriority,
)


@dataclass(frozen=True, slots=True)
class ExitSignal:
    signal_id: str
    position_id: str
    symbol: str
    reason: ExitReason
    trigger_price: Decimal
    priority: SignalPriority
    confidence: Decimal
    timestamp: datetime

    def __post_init__(self) -> None:
        if not self.signal_id.strip():
            raise ValueError(
                "Signal ID cannot be empty."
            )

        if not self.position_id.strip():
            raise ValueError(
                "Position ID cannot be empty."
            )

        if not self.symbol.strip():
            raise ValueError(
                "Signal symbol cannot be empty."
            )

        if self.trigger_price <= Decimal("0"):
            raise ValueError(
                "Trigger price must be greater than zero."
            )

        if not (
            Decimal("0")
            <= self.confidence
            <= Decimal("1")
        ):
            raise ValueError(
                "Signal confidence must be between 0 and 1."
            )

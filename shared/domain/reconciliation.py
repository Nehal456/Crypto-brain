from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum


class ReconciliationState(StrEnum):
    OPEN = "OPEN"
    EXIT_PENDING = "EXIT_PENDING"
    PARTIALLY_EXITED = "PARTIALLY_EXITED"
    CLOSED = "CLOSED"
    PROTECTION_FAILED = "PROTECTION_FAILED"


@dataclass(frozen=True, slots=True)
class ReconciliationResult:
    position_id: str
    state: ReconciliationState
    original_quantity: Decimal
    exited_quantity: Decimal
    remaining_quantity: Decimal
    critical_alert_required: bool
    reason: str

    def __post_init__(self) -> None:
        if not self.position_id.strip():
            raise ValueError(
                "Reconciliation position ID cannot be empty."
            )

        if self.original_quantity <= Decimal("0"):
            raise ValueError(
                "Original quantity must be greater than zero."
            )

        if self.exited_quantity < Decimal("0"):
            raise ValueError(
                "Exited quantity cannot be negative."
            )

        if self.remaining_quantity < Decimal("0"):
            raise ValueError(
                "Remaining quantity cannot be negative."
            )

        if (
            self.exited_quantity
            + self.remaining_quantity
            != self.original_quantity
        ):
            raise ValueError(
                "Exited and remaining quantity must equal "
                "original quantity."
            )

        if not self.reason.strip():
            raise ValueError(
                "Reconciliation reason cannot be empty."
            )

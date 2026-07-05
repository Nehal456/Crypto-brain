from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum


class OrderSide(StrEnum):
    BUY = "BUY"
    SELL = "SELL"


class ExecutionOrderStatus(StrEnum):
    SUBMITTED = "SUBMITTED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    REJECTED = "REJECTED"


@dataclass(frozen=True, slots=True)
class ExecutionRequest:
    execution_id: str
    reservation_id: str
    position_id: str
    symbol: str
    side: OrderSide
    quantity: Decimal
    requested_at: datetime

    def __post_init__(self) -> None:
        if not self.execution_id.strip():
            raise ValueError(
                "Execution ID cannot be empty."
            )

        if not self.reservation_id.strip():
            raise ValueError(
                "Reservation ID cannot be empty."
            )

        if not self.position_id.strip():
            raise ValueError(
                "Position ID cannot be empty."
            )

        if not self.symbol.strip():
            raise ValueError(
                "Execution symbol cannot be empty."
            )

        if self.quantity <= Decimal("0"):
            raise ValueError(
                "Execution quantity must be greater than zero."
            )

        if self.requested_at.tzinfo is None:
            raise ValueError(
                "Execution request timestamp must be timezone-aware."
            )


@dataclass(slots=True)
class ExecutionOrder:
    execution_id: str
    reservation_id: str
    position_id: str
    symbol: str
    side: OrderSide
    requested_quantity: Decimal
    filled_quantity: Decimal
    average_fill_price: Decimal | None
    status: ExecutionOrderStatus
    submitted_at: datetime

    @property
    def remaining_quantity(self) -> Decimal:
        return (
            self.requested_quantity
            - self.filled_quantity
        )

    @property
    def is_terminal(self) -> bool:
        return self.status in {
            ExecutionOrderStatus.FILLED,
            ExecutionOrderStatus.REJECTED,
        }

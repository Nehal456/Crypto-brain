from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum


class ExitSource(StrEnum):
    PEAK_WATCH = "PEAK_WATCH"
    PROTECTION_FUSION = "PROTECTION_FUSION"
    HARD_TRAILING_STOP = "HARD_TRAILING_STOP"
    GUARDIAN = "GUARDIAN"
    MANUAL_PHONE = "MANUAL_PHONE"
    RISK_KILL_SWITCH = "RISK_KILL_SWITCH"


class ExitReservationStatus(StrEnum):
    ACCEPTED = "ACCEPTED"
    DUPLICATE_SUPPRESSED = "DUPLICATE_SUPPRESSED"


@dataclass(frozen=True, slots=True)
class ExitRequest:
    request_id: str
    position_id: str
    symbol: str
    source: ExitSource
    trigger_price: Decimal
    requested_at: datetime
    reason: str

    def __post_init__(self) -> None:
        if not self.request_id.strip():
            raise ValueError(
                "Exit request ID cannot be empty."
            )

        if not self.position_id.strip():
            raise ValueError(
                "Exit position ID cannot be empty."
            )

        if not self.symbol.strip():
            raise ValueError(
                "Exit symbol cannot be empty."
            )

        if self.trigger_price <= Decimal("0"):
            raise ValueError(
                "Exit trigger price must be greater than zero."
            )

        if self.requested_at.tzinfo is None:
            raise ValueError(
                "Exit request timestamp must be timezone-aware."
            )

        if not self.reason.strip():
            raise ValueError(
                "Exit reason cannot be empty."
            )


@dataclass(frozen=True, slots=True)
class ExitReservation:
    reservation_id: str
    winning_request_id: str
    position_id: str
    symbol: str
    source: ExitSource
    trigger_price: Decimal
    reserved_at: datetime


@dataclass(frozen=True, slots=True)
class ExitCoordinationResult:
    status: ExitReservationStatus
    reservation: ExitReservation
    submitted_request_id: str

    @property
    def accepted(self) -> bool:
        return (
            self.status
            is ExitReservationStatus.ACCEPTED
        )

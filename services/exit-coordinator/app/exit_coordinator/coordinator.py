from threading import Lock
from uuid import uuid4

from shared.domain.exit_coordination import (
    ExitCoordinationResult,
    ExitRequest,
    ExitReservation,
    ExitReservationStatus,
)


class ExitCoordinator:
    """
    Enforce first-valid-exit-wins inside one running process.

    Distributed deployments must replace this in-memory reservation
    store with an atomic Redis or database implementation.
    """

    def __init__(self) -> None:
        self._reservations: dict[
            str,
            ExitReservation,
        ] = {}

        self._lock = Lock()

    def request_exit(
        self,
        request: ExitRequest,
    ) -> ExitCoordinationResult:
        with self._lock:
            existing = self._reservations.get(
                request.position_id
            )

            if existing is not None:
                return ExitCoordinationResult(
                    status=(
                        ExitReservationStatus
                        .DUPLICATE_SUPPRESSED
                    ),
                    reservation=existing,
                    submitted_request_id=request.request_id,
                )

            reservation = ExitReservation(
                reservation_id=str(uuid4()),
                winning_request_id=request.request_id,
                position_id=request.position_id,
                symbol=request.symbol,
                source=request.source,
                trigger_price=request.trigger_price,
                reserved_at=request.requested_at,
            )

            self._reservations[
                request.position_id
            ] = reservation

            return ExitCoordinationResult(
                status=ExitReservationStatus.ACCEPTED,
                reservation=reservation,
                submitted_request_id=request.request_id,
            )

    def get_reservation(
        self,
        position_id: str,
    ) -> ExitReservation | None:
        return self._reservations.get(
            position_id
        )

    def has_reservation(
        self,
        position_id: str,
    ) -> bool:
        return position_id in self._reservations

    def reservation_count(self) -> int:
        return len(self._reservations)

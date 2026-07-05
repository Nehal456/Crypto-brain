import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path


EXIT_COORDINATOR_APP = (
    Path(__file__).resolve().parents[3]
    / "services"
    / "exit-coordinator"
    / "app"
)

sys.path.insert(
    0,
    str(EXIT_COORDINATOR_APP),
)


from exit_coordinator.coordinator import ExitCoordinator
from shared.domain.exit_coordination import (
    ExitRequest,
    ExitReservationStatus,
    ExitSource,
)


BASE_TIME = datetime(
    2026,
    7,
    5,
    10,
    0,
    0,
    tzinfo=timezone.utc,
)


def create_request(
    *,
    request_id: str,
    position_id: str = "trade-001",
    source: ExitSource = ExitSource.PROTECTION_FUSION,
    milliseconds: int = 0,
) -> ExitRequest:
    return ExitRequest(
        request_id=request_id,
        position_id=position_id,
        symbol="BTC/USDT",
        source=source,
        trigger_price=Decimal("124.50"),
        requested_at=(
            BASE_TIME
            + timedelta(milliseconds=milliseconds)
        ),
        reason="Test exit request.",
    )


def test_first_exit_request_is_accepted() -> None:
    coordinator = ExitCoordinator()

    result = coordinator.request_exit(
        create_request(
            request_id="request-001"
        )
    )

    assert result.accepted is True

    assert (
        result.status
        is ExitReservationStatus.ACCEPTED
    )

    assert (
        result.reservation.winning_request_id
        == "request-001"
    )


def test_second_exit_request_is_suppressed() -> None:
    coordinator = ExitCoordinator()

    first = coordinator.request_exit(
        create_request(
            request_id="intelligent-exit",
            source=ExitSource.PROTECTION_FUSION,
        )
    )

    second = coordinator.request_exit(
        create_request(
            request_id="hard-exit",
            source=ExitSource.HARD_TRAILING_STOP,
            milliseconds=20,
        )
    )

    assert first.accepted is True
    assert second.accepted is False

    assert (
        second.status
        is ExitReservationStatus.DUPLICATE_SUPPRESSED
    )

    assert (
        second.reservation.winning_request_id
        == "intelligent-exit"
    )


def test_hard_exit_first_suppresses_later_intelligent_exit() -> None:
    coordinator = ExitCoordinator()

    first = coordinator.request_exit(
        create_request(
            request_id="hard-exit",
            source=ExitSource.HARD_TRAILING_STOP,
        )
    )

    second = coordinator.request_exit(
        create_request(
            request_id="intelligent-exit",
            source=ExitSource.PROTECTION_FUSION,
            milliseconds=20,
        )
    )

    assert first.accepted is True
    assert second.accepted is False

    assert (
        second.reservation.source
        is ExitSource.HARD_TRAILING_STOP
    )


def test_manual_exit_cannot_duplicate_existing_exit() -> None:
    coordinator = ExitCoordinator()

    coordinator.request_exit(
        create_request(
            request_id="guardian-exit",
            source=ExitSource.GUARDIAN,
        )
    )

    manual = coordinator.request_exit(
        create_request(
            request_id="phone-exit",
            source=ExitSource.MANUAL_PHONE,
            milliseconds=50,
        )
    )

    assert manual.accepted is False

    assert (
        manual.reservation.source
        is ExitSource.GUARDIAN
    )


def test_risk_kill_switch_cannot_duplicate_existing_exit() -> None:
    coordinator = ExitCoordinator()

    coordinator.request_exit(
        create_request(
            request_id="hard-exit",
            source=ExitSource.HARD_TRAILING_STOP,
        )
    )

    risk = coordinator.request_exit(
        create_request(
            request_id="risk-exit",
            source=ExitSource.RISK_KILL_SWITCH,
            milliseconds=10,
        )
    )

    assert risk.accepted is False


def test_positions_have_independent_reservations() -> None:
    coordinator = ExitCoordinator()

    btc = coordinator.request_exit(
        create_request(
            request_id="btc-exit",
            position_id="btc-position",
        )
    )

    eth = coordinator.request_exit(
        create_request(
            request_id="eth-exit",
            position_id="eth-position",
        )
    )

    assert btc.accepted is True
    assert eth.accepted is True
    assert coordinator.reservation_count() == 2


def test_get_reservation_returns_winner() -> None:
    coordinator = ExitCoordinator()

    coordinator.request_exit(
        create_request(
            request_id="winner"
        )
    )

    reservation = coordinator.get_reservation(
        "trade-001"
    )

    assert reservation is not None

    assert (
        reservation.winning_request_id
        == "winner"
    )


def test_unknown_position_has_no_reservation() -> None:
    coordinator = ExitCoordinator()

    assert (
        coordinator.get_reservation(
            "unknown-position"
        )
        is None
    )

    assert (
        coordinator.has_reservation(
            "unknown-position"
        )
        is False
    )


def test_concurrent_exit_requests_create_exactly_one_winner() -> None:
    coordinator = ExitCoordinator()

    requests = [
        create_request(
            request_id=f"request-{index}",
            source=ExitSource.PROTECTION_FUSION,
            milliseconds=index,
        )
        for index in range(100)
    ]

    with ThreadPoolExecutor(
        max_workers=20
    ) as executor:
        results = list(
            executor.map(
                coordinator.request_exit,
                requests,
            )
        )

    accepted = [
        result
        for result in results
        if result.accepted
    ]

    suppressed = [
        result
        for result in results
        if not result.accepted
    ]

    assert len(accepted) == 1
    assert len(suppressed) == 99
    assert coordinator.reservation_count() == 1

    winning_id = (
        accepted[0]
        .reservation
        .winning_request_id
    )

    assert all(
        result.reservation.winning_request_id
        == winning_id
        for result in results
    )


def test_repeated_same_request_is_idempotently_suppressed() -> None:
    coordinator = ExitCoordinator()

    request = create_request(
        request_id="same-request"
    )

    first = coordinator.request_exit(
        request
    )

    repeated = coordinator.request_exit(
        request
    )

    assert first.accepted is True
    assert repeated.accepted is False

    assert (
        repeated.reservation.reservation_id
        == first.reservation.reservation_id
    )

    assert coordinator.reservation_count() == 1

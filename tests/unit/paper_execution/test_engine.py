import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

import pytest


PAPER_EXECUTION_APP = (
    Path(__file__).resolve().parents[3]
    / "services"
    / "paper-execution"
    / "app"
)

sys.path.insert(
    0,
    str(PAPER_EXECUTION_APP),
)


from paper_execution.engine import PaperExecutionEngine
from shared.domain.execution import (
    ExecutionOrderStatus,
    ExecutionRequest,
    OrderSide,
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
    execution_id: str = "execution-001",
    reservation_id: str = "reservation-001",
    quantity: str = "1",
) -> ExecutionRequest:
    return ExecutionRequest(
        execution_id=execution_id,
        reservation_id=reservation_id,
        position_id="trade-001",
        symbol="BTC/USDT",
        side=OrderSide.SELL,
        quantity=Decimal(quantity),
        requested_at=BASE_TIME,
    )


def test_submit_creates_submitted_order() -> None:
    engine = PaperExecutionEngine()

    order = engine.submit(
        create_request()
    )

    assert (
        order.status
        is ExecutionOrderStatus.SUBMITTED
    )

    assert order.filled_quantity == Decimal("0")
    assert order.remaining_quantity == Decimal("1")


def test_same_execution_request_is_idempotent() -> None:
    engine = PaperExecutionEngine()
    request = create_request()

    first = engine.submit(request)
    repeated = engine.submit(request)

    assert first is repeated
    assert engine.order_count() == 1


def test_same_reservation_cannot_create_second_order() -> None:
    engine = PaperExecutionEngine()

    first = engine.submit(
        create_request(
            execution_id="execution-001"
        )
    )

    second = engine.submit(
        create_request(
            execution_id="execution-002"
        )
    )

    assert first is second
    assert engine.order_count() == 1


def test_partial_fill_updates_remaining_quantity() -> None:
    engine = PaperExecutionEngine()

    engine.submit(
        create_request(quantity="1")
    )

    order = engine.apply_fill(
        execution_id="execution-001",
        quantity=Decimal("0.40"),
        price=Decimal("124.50"),
        filled_at=BASE_TIME + timedelta(seconds=1),
    )

    assert (
        order.status
        is ExecutionOrderStatus.PARTIALLY_FILLED
    )

    assert (
        order.filled_quantity
        == Decimal("0.40")
    )

    assert (
        order.remaining_quantity
        == Decimal("0.60")
    )


def test_multiple_fills_calculate_weighted_average_price() -> None:
    engine = PaperExecutionEngine()

    engine.submit(
        create_request(quantity="1")
    )

    engine.apply_fill(
        execution_id="execution-001",
        quantity=Decimal("0.25"),
        price=Decimal("124"),
        filled_at=BASE_TIME + timedelta(seconds=1),
    )

    order = engine.apply_fill(
        execution_id="execution-001",
        quantity=Decimal("0.75"),
        price=Decimal("120"),
        filled_at=BASE_TIME + timedelta(seconds=2),
    )

    assert (
        order.average_fill_price
        == Decimal("121")
    )

    assert (
        order.status
        is ExecutionOrderStatus.FILLED
    )


def test_complete_fill_marks_order_filled() -> None:
    engine = PaperExecutionEngine()

    engine.submit(
        create_request()
    )

    order = engine.apply_fill(
        execution_id="execution-001",
        quantity=Decimal("1"),
        price=Decimal("124.50"),
        filled_at=BASE_TIME + timedelta(seconds=1),
    )

    assert (
        order.status
        is ExecutionOrderStatus.FILLED
    )

    assert order.remaining_quantity == Decimal("0")


def test_overfill_is_rejected() -> None:
    engine = PaperExecutionEngine()

    engine.submit(
        create_request()
    )

    with pytest.raises(
        ValueError,
        match="exceeds remaining",
    ):
        engine.apply_fill(
            execution_id="execution-001",
            quantity=Decimal("1.01"),
            price=Decimal("124"),
            filled_at=BASE_TIME + timedelta(seconds=1),
        )


def test_filled_order_cannot_receive_another_fill() -> None:
    engine = PaperExecutionEngine()

    engine.submit(
        create_request()
    )

    engine.apply_fill(
        execution_id="execution-001",
        quantity=Decimal("1"),
        price=Decimal("124"),
        filled_at=BASE_TIME + timedelta(seconds=1),
    )

    with pytest.raises(
        ValueError,
        match="Terminal",
    ):
        engine.apply_fill(
            execution_id="execution-001",
            quantity=Decimal("0.1"),
            price=Decimal("123"),
            filled_at=BASE_TIME + timedelta(seconds=2),
        )


def test_unfilled_order_can_be_rejected() -> None:
    engine = PaperExecutionEngine()

    engine.submit(
        create_request()
    )

    order = engine.reject(
        "execution-001"
    )

    assert (
        order.status
        is ExecutionOrderStatus.REJECTED
    )


def test_partially_filled_order_cannot_be_wholly_rejected() -> None:
    engine = PaperExecutionEngine()

    engine.submit(
        create_request()
    )

    engine.apply_fill(
        execution_id="execution-001",
        quantity=Decimal("0.25"),
        price=Decimal("124"),
        filled_at=BASE_TIME + timedelta(seconds=1),
    )

    with pytest.raises(
        ValueError,
        match="Partially filled",
    ):
        engine.reject(
            "execution-001"
        )


def test_unknown_order_fill_is_rejected() -> None:
    engine = PaperExecutionEngine()

    with pytest.raises(
        ValueError,
        match="does not exist",
    ):
        engine.apply_fill(
            execution_id="unknown",
            quantity=Decimal("1"),
            price=Decimal("124"),
            filled_at=BASE_TIME,
        )


def test_naive_fill_timestamp_is_rejected() -> None:
    engine = PaperExecutionEngine()

    engine.submit(
        create_request()
    )

    with pytest.raises(
        ValueError,
        match="timezone-aware",
    ):
        engine.apply_fill(
            execution_id="execution-001",
            quantity=Decimal("1"),
            price=Decimal("124"),
            filled_at=datetime(
                2026,
                7,
                5,
                10,
                0,
                1,
            ),
        )

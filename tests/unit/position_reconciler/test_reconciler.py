import sys
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

import pytest


RECONCILER_APP = (
    Path(__file__).resolve().parents[3]
    / "services"
    / "position-reconciler"
    / "app"
)

sys.path.insert(
    0,
    str(RECONCILER_APP),
)


from position_reconciler.reconciler import PositionReconciler
from shared.domain.enums import PositionState
from shared.domain.execution import (
    ExecutionOrder,
    ExecutionOrderStatus,
    OrderSide,
)
from shared.domain.position import Position
from shared.domain.reconciliation import ReconciliationState


BASE_TIME = datetime(
    2026,
    7,
    5,
    10,
    0,
    0,
    tzinfo=timezone.utc,
)


def create_position() -> Position:
    return Position(
        position_id="trade-001",
        symbol="BTC/USDT",
        entry_price=Decimal("100"),
        quantity=Decimal("1"),
        peak_price=Decimal("125"),
        current_price=Decimal("124"),
    )


def create_order(
    *,
    status: ExecutionOrderStatus,
    filled_quantity: str = "0",
    requested_quantity: str = "1",
    position_id: str = "trade-001",
    symbol: str = "BTC/USDT",
    side: OrderSide = OrderSide.SELL,
) -> ExecutionOrder:
    average_fill_price = None

    if Decimal(filled_quantity) > Decimal("0"):
        average_fill_price = Decimal("124")

    return ExecutionOrder(
        execution_id="execution-001",
        reservation_id="reservation-001",
        position_id=position_id,
        symbol=symbol,
        side=side,
        requested_quantity=Decimal(requested_quantity),
        filled_quantity=Decimal(filled_quantity),
        average_fill_price=average_fill_price,
        status=status,
        submitted_at=BASE_TIME,
    )


def test_submitted_exit_is_pending() -> None:
    reconciler = PositionReconciler()
    position = create_position()

    result = reconciler.reconcile(
        position,
        create_order(
            status=ExecutionOrderStatus.SUBMITTED
        ),
    )

    assert result.state is ReconciliationState.EXIT_PENDING
    assert result.remaining_quantity == Decimal("1")
    assert position.state is PositionState.OPEN


def test_partial_fill_preserves_remaining_exposure() -> None:
    reconciler = PositionReconciler()
    position = create_position()

    result = reconciler.reconcile(
        position,
        create_order(
            status=ExecutionOrderStatus.PARTIALLY_FILLED,
            filled_quantity="0.40",
        ),
    )

    assert (
        result.state
        is ReconciliationState.PARTIALLY_EXITED
    )

    assert result.exited_quantity == Decimal("0.40")
    assert result.remaining_quantity == Decimal("0.60")
    assert position.state is PositionState.OPEN


def test_full_fill_closes_position() -> None:
    reconciler = PositionReconciler()
    position = create_position()

    result = reconciler.reconcile(
        position,
        create_order(
            status=ExecutionOrderStatus.FILLED,
            filled_quantity="1",
        ),
    )

    assert result.state is ReconciliationState.CLOSED
    assert result.remaining_quantity == Decimal("0")
    assert position.state is PositionState.CLOSED


def test_rejected_protective_exit_requires_critical_alert() -> None:
    reconciler = PositionReconciler()
    position = create_position()

    result = reconciler.reconcile(
        position,
        create_order(
            status=ExecutionOrderStatus.REJECTED
        ),
    )

    assert (
        result.state
        is ReconciliationState.PROTECTION_FAILED
    )

    assert result.critical_alert_required is True
    assert result.remaining_quantity == Decimal("1")
    assert position.state is PositionState.OPEN


def test_submitted_order_does_not_close_position() -> None:
    reconciler = PositionReconciler()
    position = create_position()

    reconciler.reconcile(
        position,
        create_order(
            status=ExecutionOrderStatus.SUBMITTED
        ),
    )

    assert position.state is PositionState.OPEN


def test_partial_fill_does_not_close_position() -> None:
    reconciler = PositionReconciler()
    position = create_position()

    reconciler.reconcile(
        position,
        create_order(
            status=ExecutionOrderStatus.PARTIALLY_FILLED,
            filled_quantity="0.99",
        ),
    )

    assert position.state is PositionState.OPEN


def test_position_id_mismatch_is_rejected() -> None:
    reconciler = PositionReconciler()

    with pytest.raises(
        ValueError,
        match="position does not match",
    ):
        reconciler.reconcile(
            create_position(),
            create_order(
                status=ExecutionOrderStatus.SUBMITTED,
                position_id="different-position",
            ),
        )


def test_symbol_mismatch_is_rejected() -> None:
    reconciler = PositionReconciler()

    with pytest.raises(
        ValueError,
        match="symbol does not match",
    ):
        reconciler.reconcile(
            create_position(),
            create_order(
                status=ExecutionOrderStatus.SUBMITTED,
                symbol="ETH/USDT",
            ),
        )


def test_buy_order_cannot_be_used_as_exit() -> None:
    reconciler = PositionReconciler()

    with pytest.raises(
        ValueError,
        match="SELL",
    ):
        reconciler.reconcile(
            create_position(),
            create_order(
                status=ExecutionOrderStatus.SUBMITTED,
                side=OrderSide.BUY,
            ),
        )


def test_execution_fill_cannot_exceed_position_quantity() -> None:
    reconciler = PositionReconciler()

    with pytest.raises(
        ValueError,
        match="exceeds position quantity",
    ):
        reconciler.reconcile(
            create_position(),
            create_order(
                status=ExecutionOrderStatus.FILLED,
                filled_quantity="1.10",
                requested_quantity="1.10",
            ),
        )


def test_filled_order_must_cover_full_position() -> None:
    reconciler = PositionReconciler()

    with pytest.raises(
        ValueError,
        match="full position quantity",
    ):
        reconciler.reconcile(
            create_position(),
            create_order(
                status=ExecutionOrderStatus.FILLED,
                filled_quantity="0.80",
                requested_quantity="0.80",
            ),
        )


def test_closed_position_cannot_be_reconciled_again() -> None:
    reconciler = PositionReconciler()
    position = create_position()

    position.state = PositionState.CLOSED

    with pytest.raises(
        ValueError,
        match="Closed position",
    ):
        reconciler.reconcile(
            position,
            create_order(
                status=ExecutionOrderStatus.SUBMITTED
            ),
        )

from datetime import datetime
from decimal import Decimal

from shared.domain.execution import (
    ExecutionOrder,
    ExecutionOrderStatus,
    ExecutionRequest,
)


class PaperExecutionEngine:
    """Simulate exchange order submission and fills."""

    def __init__(self) -> None:
        self._orders: dict[
            str,
            ExecutionOrder,
        ] = {}

        self._reservation_orders: dict[
            str,
            str,
        ] = {}

    def submit(
        self,
        request: ExecutionRequest,
    ) -> ExecutionOrder:
        existing_execution_id = (
            self._reservation_orders.get(
                request.reservation_id
            )
        )

        if existing_execution_id is not None:
            return self._orders[
                existing_execution_id
            ]

        if request.execution_id in self._orders:
            return self._orders[
                request.execution_id
            ]

        order = ExecutionOrder(
            execution_id=request.execution_id,
            reservation_id=request.reservation_id,
            position_id=request.position_id,
            symbol=request.symbol,
            side=request.side,
            requested_quantity=request.quantity,
            filled_quantity=Decimal("0"),
            average_fill_price=None,
            status=ExecutionOrderStatus.SUBMITTED,
            submitted_at=request.requested_at,
        )

        self._orders[
            request.execution_id
        ] = order

        self._reservation_orders[
            request.reservation_id
        ] = request.execution_id

        return order

    def apply_fill(
        self,
        execution_id: str,
        quantity: Decimal,
        price: Decimal,
        filled_at: datetime,
    ) -> ExecutionOrder:
        order = self._require_order(
            execution_id
        )

        if filled_at.tzinfo is None:
            raise ValueError(
                "Fill timestamp must be timezone-aware."
            )

        if quantity <= Decimal("0"):
            raise ValueError(
                "Fill quantity must be greater than zero."
            )

        if price <= Decimal("0"):
            raise ValueError(
                "Fill price must be greater than zero."
            )

        if order.is_terminal:
            raise ValueError(
                "Terminal execution order cannot receive fills."
            )

        if quantity > order.remaining_quantity:
            raise ValueError(
                "Fill quantity exceeds remaining order quantity."
            )

        previous_notional = (
            (
                order.average_fill_price
                or Decimal("0")
            )
            * order.filled_quantity
        )

        fill_notional = price * quantity

        new_filled_quantity = (
            order.filled_quantity
            + quantity
        )

        order.average_fill_price = (
            previous_notional
            + fill_notional
        ) / new_filled_quantity

        order.filled_quantity = (
            new_filled_quantity
        )

        if (
            order.filled_quantity
            == order.requested_quantity
        ):
            order.status = (
                ExecutionOrderStatus.FILLED
            )
        else:
            order.status = (
                ExecutionOrderStatus
                .PARTIALLY_FILLED
            )

        return order

    def reject(
        self,
        execution_id: str,
    ) -> ExecutionOrder:
        order = self._require_order(
            execution_id
        )

        if order.is_terminal:
            raise ValueError(
                "Terminal execution order cannot be rejected."
            )

        if order.filled_quantity > Decimal("0"):
            raise ValueError(
                "Partially filled order cannot be rejected "
                "as a whole."
            )

        order.status = (
            ExecutionOrderStatus.REJECTED
        )

        return order

    def get_order(
        self,
        execution_id: str,
    ) -> ExecutionOrder | None:
        return self._orders.get(
            execution_id
        )

    def order_count(self) -> int:
        return len(self._orders)

    def _require_order(
        self,
        execution_id: str,
    ) -> ExecutionOrder:
        order = self.get_order(
            execution_id
        )

        if order is None:
            raise ValueError(
                "Execution order does not exist."
            )

        return order

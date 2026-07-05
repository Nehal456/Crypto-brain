from decimal import Decimal

from shared.domain.enums import PositionState
from shared.domain.execution import (
    ExecutionOrder,
    ExecutionOrderStatus,
    OrderSide,
)
from shared.domain.position import Position
from shared.domain.reconciliation import (
    ReconciliationResult,
    ReconciliationState,
)


class PositionReconciler:
    """Reconcile execution truth with position lifecycle."""

    def reconcile(
        self,
        position: Position,
        order: ExecutionOrder,
    ) -> ReconciliationResult:
        self._validate_relationship(
            position,
            order,
        )

        original_quantity = position.quantity
        exited_quantity = order.filled_quantity

        if exited_quantity > original_quantity:
            raise ValueError(
                "Execution fill exceeds position quantity."
            )

        remaining_quantity = (
            original_quantity
            - exited_quantity
        )

        if (
            order.status
            is ExecutionOrderStatus.REJECTED
        ):
            return self._result(
                position=position,
                state=(
                    ReconciliationState
                    .PROTECTION_FAILED
                ),
                original_quantity=original_quantity,
                exited_quantity=Decimal("0"),
                remaining_quantity=original_quantity,
                critical_alert_required=True,
                reason=(
                    "Protective exit order was rejected; "
                    "position remains fully exposed."
                ),
            )

        if (
            order.status
            is ExecutionOrderStatus.SUBMITTED
        ):
            return self._result(
                position=position,
                state=ReconciliationState.EXIT_PENDING,
                original_quantity=original_quantity,
                exited_quantity=Decimal("0"),
                remaining_quantity=original_quantity,
                critical_alert_required=False,
                reason=(
                    "Protective exit order is submitted "
                    "and awaiting execution."
                ),
            )

        if (
            order.status
            is ExecutionOrderStatus.PARTIALLY_FILLED
        ):
            return self._result(
                position=position,
                state=(
                    ReconciliationState
                    .PARTIALLY_EXITED
                ),
                original_quantity=original_quantity,
                exited_quantity=exited_quantity,
                remaining_quantity=remaining_quantity,
                critical_alert_required=False,
                reason=(
                    "Protective exit is partially filled; "
                    "remaining exposure is still open."
                ),
            )

        if (
            order.status
            is ExecutionOrderStatus.FILLED
        ):
            if remaining_quantity != Decimal("0"):
                raise ValueError(
                    "Filled exit order must cover the full "
                    "position quantity."
                )

            position.state = PositionState.CLOSED

            return self._result(
                position=position,
                state=ReconciliationState.CLOSED,
                original_quantity=original_quantity,
                exited_quantity=exited_quantity,
                remaining_quantity=Decimal("0"),
                critical_alert_required=False,
                reason=(
                    "Protective exit fully filled; "
                    "position is closed."
                ),
            )

        raise ValueError(
            "Unsupported execution order status."
        )

    @staticmethod
    def _validate_relationship(
        position: Position,
        order: ExecutionOrder,
    ) -> None:
        if order.position_id != position.position_id:
            raise ValueError(
                "Execution order position does not match position."
            )

        if order.symbol != position.symbol:
            raise ValueError(
                "Execution order symbol does not match position."
            )

        if order.side is not OrderSide.SELL:
            raise ValueError(
                "Position reconciler only accepts SELL exit orders."
            )

        if position.state is PositionState.CLOSED:
            raise ValueError(
                "Closed position cannot be reconciled again."
            )

    @staticmethod
    def _result(
        *,
        position: Position,
        state: ReconciliationState,
        original_quantity: Decimal,
        exited_quantity: Decimal,
        remaining_quantity: Decimal,
        critical_alert_required: bool,
        reason: str,
    ) -> ReconciliationResult:
        return ReconciliationResult(
            position_id=position.position_id,
            state=state,
            original_quantity=original_quantity,
            exited_quantity=exited_quantity,
            remaining_quantity=remaining_quantity,
            critical_alert_required=critical_alert_required,
            reason=reason,
        )

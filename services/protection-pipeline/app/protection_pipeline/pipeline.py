from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import Enum
from uuid import uuid4

from exit_coordinator.coordinator import ExitCoordinator
from microstructure.engine import MicrostructureEngine
from paper_execution.engine import PaperExecutionEngine
from peak_watch.engine import PeakWatchEngine
from position_reconciler.reconciler import PositionReconciler
from protection_fusion.engine import ProtectionFusionEngine

from shared.domain.enums import (
    ExitReason,
    PositionState,
    SignalPriority,
)
from shared.domain.execution import (
    ExecutionRequest,
    OrderSide,
)
from shared.domain.exit_coordination import (
    ExitRequest,
    ExitSource,
)
from shared.domain.position import Position
from shared.domain.signals import ExitSignal


class ProtectionPipeline:
    """
    Coordinate the complete Crypto Brain protection path.

    Peak Watch
        +
    Microstructure
        ↓
    Protection Fusion
        ↓
    Exit Coordinator
        ↓
    Paper Execution
        ↓
    Position Reconciliation
    """

    def __init__(self) -> None:
        self.peak_watch = PeakWatchEngine()
        self.microstructure = MicrostructureEngine()
        self.fusion = ProtectionFusionEngine()
        self.exit_coordinator = ExitCoordinator()
        self.execution = PaperExecutionEngine()
        self.reconciler = PositionReconciler()

    def process_tick(
        self,
        position: Position,
        tick,
    ):
        if position.state is not PositionState.OPEN:
            return None

        peak_signal = self.peak_watch.process_tick(
            position,
            tick,
            allow_intelligent_exit=False,
        )

        peak_evidence = (
            self.peak_watch.calculate_reversal_evidence(
                position
            )
        )

        microstructure_evidence = (
            self.microstructure.calculate_evidence(
                position.symbol
            )
        )

        signal: ExitSignal | None

        if (
            peak_signal is not None
            and peak_signal.reason
            is ExitReason.HARD_TRAILING_STOP
        ):
            signal = peak_signal

        else:
            assessment = self.fusion.assess(
                position=position,
                peak_watch_score=(
                    peak_evidence.reversal_score
                ),
                microstructure_score=(
                    microstructure_evidence.danger_score
                ),
            )

            signal = self._assessment_signal(
                position=position,
                assessment=assessment,
                timestamp=tick.timestamp,
            )

        if signal is None:
            return None

        exit_request = ExitRequest(
            request_id=str(uuid4()),
            position_id=position.position_id,
            symbol=position.symbol,
            source=self._exit_source(signal),
            trigger_price=signal.trigger_price,
            requested_at=signal.timestamp,
            reason=self._reason_text(
                signal.reason
            ),
        )

        coordination = (
            self.exit_coordinator.request_exit(
                exit_request
            )
        )

        if not coordination.accepted:
            return coordination

        execution_request = ExecutionRequest(
            execution_id=str(uuid4()),
            reservation_id=(
                coordination
                .reservation
                .reservation_id
            ),
            position_id=position.position_id,
            symbol=position.symbol,
            side=OrderSide.SELL,
            quantity=position.quantity,
            requested_at=signal.timestamp,
        )

        order = self.execution.submit(
            execution_request
        )

        return order

    def apply_fill_and_reconcile(
        self,
        position: Position,
        execution_id: str,
        quantity: Decimal,
        price: Decimal,
        filled_at: datetime,
    ):
        order = self.execution.apply_fill(
            execution_id=execution_id,
            quantity=quantity,
            price=price,
            filled_at=filled_at,
        )

        return self.reconciler.reconcile(
            position=position,
            order=order,
        )

    def reject_and_reconcile(
        self,
        position: Position,
        execution_id: str,
    ):
        order = self.execution.reject(
            execution_id
        )

        return self.reconciler.reconcile(
            position=position,
            order=order,
        )

    @staticmethod
    def _exit_source(
        signal: ExitSignal,
    ) -> ExitSource:
        if (
            signal.reason
            is ExitReason.HARD_TRAILING_STOP
        ):
            return (
                ExitSource.HARD_TRAILING_STOP
            )

        return ExitSource.PROTECTION_FUSION

    @staticmethod
    def _reason_text(
        reason,
    ) -> str:
        if isinstance(reason, Enum):
            return str(reason.value)

        return str(reason)

    @staticmethod
    def _assessment_signal(
        position: Position,
        assessment,
        timestamp: datetime,
    ) -> ExitSignal | None:
        decision = getattr(
            assessment,
            "decision",
            None,
        )

        should_exit = False

        if decision is not None:
            decision_name = getattr(
                decision,
                "value",
                str(decision),
            )

            should_exit = (
                "EXIT"
                in str(decision_name).upper()
            )

        if not should_exit:
            for name in (
                "should_exit",
                "exit_required",
                "confirmed_exit",
            ):
                if hasattr(assessment, name):
                    should_exit = bool(
                        getattr(assessment, name)
                    )
                    break

        if not should_exit:
            action = getattr(
                assessment,
                "action",
                None,
            )

            if action is not None:
                should_exit = (
                    "EXIT"
                    in str(action).upper()
                )

        if not should_exit:
            return None

        confidence = getattr(
            assessment,
            "fused_danger_score",
            getattr(
                assessment,
                "combined_score",
                getattr(
                    assessment,
                    "confidence",
                    Decimal("1"),
                ),
            ),
        )

        confidence = Decimal(
            str(confidence)
        )

        if confidence > Decimal("1"):
            confidence = Decimal("1")

        if confidence < Decimal("0"):
            confidence = Decimal("0")

        return ExitSignal(
            signal_id=str(uuid4()),
            position_id=position.position_id,
            symbol=position.symbol,
            reason=ExitReason.INTELLIGENT_PEAK_REVERSAL,
            trigger_price=position.current_price,
            priority=SignalPriority.HIGH,
            confidence=confidence,
            timestamp=timestamp,
        )

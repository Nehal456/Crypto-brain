from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from paper_execution.engine import PaperExecutionEngine

from shared.domain.decision import DecisionAction
from shared.domain.execution import (
    ExecutionOrder,
    ExecutionRequest,
    OrderSide,
)
from shared.domain.pipeline import TradingPipelineResult


class ExecutionOrchestrator:
    """
    Converts an approved TradingPipelineResult into an
    ExecutionRequest and submits it to the execution engine.
    """

    def __init__(
        self,
        execution_engine: PaperExecutionEngine | None = None,
    ) -> None:
        self._execution_engine = (
            execution_engine
            if execution_engine is not None
            else PaperExecutionEngine()
        )

    def submit(
        self,
        pipeline_result: TradingPipelineResult,
        *,
        symbol: str,
        quantity: Decimal,
        reservation_id: str,
        position_id: str,
    ) -> ExecutionOrder:

        if not pipeline_result.approved:
            raise ValueError(
                "Trading pipeline result is not approved."
            )

        if pipeline_result.decision is None:
            raise ValueError(
                "Trading decision is missing."
            )

        side = (
            OrderSide.BUY
            if pipeline_result.decision.action
            == DecisionAction.BUY
            else OrderSide.SELL
        )

        request = ExecutionRequest(
            execution_id=str(uuid4()),
            reservation_id=reservation_id,
            position_id=position_id,
            symbol=symbol,
            side=side,
            quantity=quantity,
            requested_at=datetime.now(
                timezone.utc,
            ),
        )

        return self._execution_engine.submit(
            request,
        )

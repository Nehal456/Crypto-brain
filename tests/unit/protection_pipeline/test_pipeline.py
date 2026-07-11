from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
import sys

import pytest

from shared.domain.exit_coordination import ExitReservationStatus

from shared.domain.exit_coordination import ExitReservationStatus


ROOT = Path(__file__).resolve().parents[3]

SERVICE_APPS = (
    "peak-watch-engine",
    "microstructure-engine",
    "protection-fusion",
    "exit-coordinator",
    "paper-execution",
    "position-reconciler",
    "protection-pipeline",
)

for service in SERVICE_APPS:
    sys.path.insert(
        0,
        str(
            ROOT
            / "services"
            / service
            / "app"
        ),
    )


from protection_pipeline.pipeline import ProtectionPipeline
from shared.domain.enums import PositionState
from shared.domain.execution import ExecutionOrderStatus
from shared.domain.exit_coordination import ExitSource
from shared.domain.market import PriceTick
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
        position_id="pipeline-position",
        symbol="BTC/USDT",
        entry_price=Decimal("100"),
        quantity=Decimal("1"),
        peak_price=Decimal("100"),
        current_price=Decimal("100"),
    )


def tick(
    price: str,
    milliseconds: int,
) -> PriceTick:
    return PriceTick(
        symbol="BTC/USDT",
        price=Decimal(price),
        timestamp=(
            BASE_TIME
            + timedelta(milliseconds=milliseconds)
        ),
        source="pipeline-test",
    )


def test_winner_can_continue_running() -> None:
    pipeline = ProtectionPipeline()
    position = create_position()

    result = pipeline.process_tick(
        position,
        tick("110", 0),
    )

    assert result is None
    assert position.state is PositionState.OPEN
    assert position.peak_price == Decimal("110")


def test_first_small_pullback_does_not_sell() -> None:
    pipeline = ProtectionPipeline()
    position = create_position()

    pipeline.process_tick(
        position,
        tick("125", 0),
    )

    result = pipeline.process_tick(
        position,
        tick("124.99", 100),
    )

    assert result is None
    assert position.state is PositionState.OPEN
    assert pipeline.exit_coordinator.reservation_count() == 0
    assert pipeline.execution.order_count() == 0


def test_pullback_recovery_creates_new_peak_and_keeps_running() -> None:
    pipeline = ProtectionPipeline()
    position = create_position()

    pipeline.process_tick(
        position,
        tick("125", 0),
    )

    pipeline.process_tick(
        position,
        tick("124.99", 100),
    )

    pipeline.process_tick(
        position,
        tick("125.10", 200),
    )

    pipeline.process_tick(
        position,
        tick("126", 300),
    )

    result = pipeline.process_tick(
        position,
        tick("130", 400),
    )

    assert result is None
    assert position.peak_price == Decimal("130")
    assert position.current_price == Decimal("130")
    assert position.state is PositionState.OPEN
    assert pipeline.execution.order_count() == 0


def test_hard_one_percent_trailing_exit_reaches_execution() -> None:
    pipeline = ProtectionPipeline()
    position = create_position()

    pipeline.process_tick(
        position,
        tick("125", 0),
    )

    order = pipeline.process_tick(
        position,
        tick("123.75", 100),
    )

    assert order is not None

    assert (
        order.status
        is ExecutionOrderStatus.SUBMITTED
    )

    assert pipeline.exit_coordinator.reservation_count() == 1
    assert pipeline.execution.order_count() == 1

    reservation = (
        pipeline.exit_coordinator.get_reservation(
            position.position_id
        )
    )

    assert reservation is not None

    assert (
        reservation.source
        is ExitSource.HARD_TRAILING_STOP
    )


def test_full_fill_closes_position_end_to_end() -> None:
    pipeline = ProtectionPipeline()
    position = create_position()

    pipeline.process_tick(
        position,
        tick("125", 0),
    )

    order = pipeline.process_tick(
        position,
        tick("123.75", 100),
    )

    result = pipeline.apply_fill_and_reconcile(
        position=position,
        execution_id=order.execution_id,
        quantity=Decimal("1"),
        price=Decimal("123.70"),
        filled_at=BASE_TIME + timedelta(milliseconds=150),
    )

    assert result.state is ReconciliationState.CLOSED
    assert result.remaining_quantity == Decimal("0")
    assert position.state is PositionState.CLOSED


def test_partial_fill_preserves_remaining_exposure_end_to_end() -> None:
    pipeline = ProtectionPipeline()
    position = create_position()

    pipeline.process_tick(
        position,
        tick("125", 0),
    )

    order = pipeline.process_tick(
        position,
        tick("123.75", 100),
    )

    result = pipeline.apply_fill_and_reconcile(
        position=position,
        execution_id=order.execution_id,
        quantity=Decimal("0.40"),
        price=Decimal("123.70"),
        filled_at=BASE_TIME + timedelta(milliseconds=150),
    )

    assert (
        result.state
        is ReconciliationState.PARTIALLY_EXITED
    )

    assert result.exited_quantity == Decimal("0.40")
    assert result.remaining_quantity == Decimal("0.60")
    assert (
        position.state
        is PositionState.EXIT_SIGNALLED
    )


def test_rejected_protective_exit_enters_critical_failure_state() -> None:
    pipeline = ProtectionPipeline()
    position = create_position()

    pipeline.process_tick(
        position,
        tick("125", 0),
    )

    order = pipeline.process_tick(
        position,
        tick("123.75", 100),
    )

    result = pipeline.reject_and_reconcile(
        position=position,
        execution_id=order.execution_id,
    )

    assert (
        result.state
        is ReconciliationState.PROTECTION_FAILED
    )

    assert result.critical_alert_required is True
    assert result.remaining_quantity == Decimal("1")
    assert (
        position.state
        is PositionState.EXIT_SIGNALLED
    )


def test_exit_signalled_position_cannot_create_second_order() -> None:
    pipeline = ProtectionPipeline()
    position = create_position()

    pipeline.process_tick(
        position,
        tick("125", 0),
    )

    first_order = pipeline.process_tick(
        position,
        tick("123.75", 100),
    )

    second_result = pipeline.process_tick(
        position,
        tick("123.50", 120),
    )

    assert first_order is not None

    assert (
        position.state
        is PositionState.EXIT_SIGNALLED
    )

    assert second_result is None

    assert (
        pipeline.exit_coordinator.reservation_count()
        == 1
    )

    assert pipeline.execution.order_count() == 1


def test_closed_position_is_ignored() -> None:
    pipeline = ProtectionPipeline()
    position = create_position()

    position.state = PositionState.CLOSED

    result = pipeline.process_tick(
        position,
        tick("90", 0),
    )

    assert result is None
    assert pipeline.exit_coordinator.reservation_count() == 0
    assert pipeline.execution.order_count() == 0


def test_pipeline_rejects_out_of_order_price_ticks() -> None:
    pipeline = ProtectionPipeline()
    position = create_position()

    pipeline.process_tick(
        position,
        tick("125", 200),
    )

    with pytest.raises(
        ValueError,
        match="strictly increasing",
    ):
        pipeline.process_tick(
            position,
            tick("124", 100),
        )


def test_real_microstructure_danger_can_exit_before_one_percent() -> None:
    from shared.domain.microstructure import (
        ExchangePrice,
        MarketTrade,
        OrderBookSnapshot,
        TradeSide,
    )

    pipeline = ProtectionPipeline()
    position = create_position()

    # Winner runs from 100 to 130.
    pipeline.process_tick(
        position,
        tick("110", 0),
    )

    pipeline.process_tick(
        position,
        tick("120", 100),
    )

    pipeline.process_tick(
        position,
        tick("130", 200),
    )

    assert position.peak_price == Decimal("130")

    hard_exit_price = (
        position.hard_trailing_exit_price
    )

    assert hard_exit_price == Decimal("128.700")

    # Healthy baseline order books.
    pipeline.microstructure.ingest_order_book(
        OrderBookSnapshot(
            symbol="BTC/USDT",
            best_bid=Decimal("129.98"),
            best_ask=Decimal("130.00"),
            bid_depth=Decimal("1000"),
            ask_depth=Decimal("1000"),
            timestamp=BASE_TIME
            + timedelta(milliseconds=210),
            source="binance",
        )
    )

    pipeline.microstructure.ingest_order_book(
        OrderBookSnapshot(
            symbol="BTC/USDT",
            best_bid=Decimal("129.97"),
            best_ask=Decimal("130.00"),
            bid_depth=Decimal("950"),
            ask_depth=Decimal("1000"),
            timestamp=BASE_TIME
            + timedelta(milliseconds=220),
            source="binance",
        )
    )

    # Bid liquidity collapses and spread expands.
    pipeline.microstructure.ingest_order_book(
        OrderBookSnapshot(
            symbol="BTC/USDT",
            best_bid=Decimal("128.90"),
            best_ask=Decimal("129.90"),
            bid_depth=Decimal("40"),
            ask_depth=Decimal("1800"),
            timestamp=BASE_TIME
            + timedelta(milliseconds=230),
            source="binance",
        )
    )

    # Normal trade-flow baseline.
    pipeline.microstructure.ingest_trade(
        MarketTrade(
            symbol="BTC/USDT",
            price=Decimal("129.98"),
            quantity=Decimal("1"),
            side=TradeSide.BUY,
            timestamp=BASE_TIME
            + timedelta(milliseconds=240),
            source="binance",
        )
    )

    pipeline.microstructure.ingest_trade(
        MarketTrade(
            symbol="BTC/USDT",
            price=Decimal("129.95"),
            quantity=Decimal("1"),
            side=TradeSide.SELL,
            timestamp=BASE_TIME
            + timedelta(milliseconds=250),
            source="binance",
        )
    )

    # Aggressive and abnormally large sell flow.
    pipeline.microstructure.ingest_trade(
        MarketTrade(
            symbol="BTC/USDT",
            price=Decimal("129.60"),
            quantity=Decimal("100"),
            side=TradeSide.SELL,
            timestamp=BASE_TIME
            + timedelta(milliseconds=260),
            source="binance",
        )
    )

    pipeline.microstructure.ingest_trade(
        MarketTrade(
            symbol="BTC/USDT",
            price=Decimal("129.40"),
            quantity=Decimal("150"),
            side=TradeSide.SELL,
            timestamp=BASE_TIME
            + timedelta(milliseconds=270),
            source="binance",
        )
    )

    # Cross-exchange price divergence.
    pipeline.microstructure.ingest_exchange_price(
        ExchangePrice(
            symbol="BTC/USDT",
            price=Decimal("129.90"),
            timestamp=BASE_TIME
            + timedelta(milliseconds=280),
            source="binance",
        )
    )

    pipeline.microstructure.ingest_exchange_price(
        ExchangePrice(
            symbol="BTC/USDT",
            price=Decimal("127.00"),
            timestamp=BASE_TIME
            + timedelta(milliseconds=280),
            source="coinbase",
        )
    )

    pipeline.microstructure.ingest_exchange_price(
        ExchangePrice(
            symbol="BTC/USDT",
            price=Decimal("126.50"),
            timestamp=BASE_TIME
            + timedelta(milliseconds=290),
            source="coinbase",
        )
    )

    evidence = (
        pipeline.microstructure.calculate_evidence(
            "BTC/USDT"
        )
    )

    # Real engine evidence, not a hard-coded danger score.
    assert evidence.danger_score > Decimal("0")

    # Price reversal begins while still above the hard 1% exit.
    first_result = pipeline.process_tick(
        position,
        tick("129.90", 300),
    )

    second_result = pipeline.process_tick(
        position,
        tick("129.60", 310),
    )

    results = (
        first_result,
        second_result,
    )

    submitted_orders = [
        result
        for result in results
        if (
            result is not None
            and getattr(
                result,
                "status",
                None,
            )
            is ExecutionOrderStatus.SUBMITTED
        )
    ]

    # Exactly one intelligent protective order must win.
    assert len(submitted_orders) == 1

    order = submitted_orders[0]

    # The intelligent exit occurred before the hard 1% trail.
    assert (
        position.current_price
        > position.hard_trailing_exit_price
    )

    assert pipeline.execution.order_count() == 1

    reservation = (
        pipeline.exit_coordinator.get_reservation(
            position.position_id
        )
    )

    assert reservation is not None

    # Exit Point 1 belongs to Protection Fusion.
    assert (
        reservation.source
        is ExitSource.PROTECTION_FUSION
    )

    # A later danger tick must never create a second order.
    duplicate_result = pipeline.process_tick(
        position,
        tick("129.00", 320),
    )

    assert duplicate_result is not None

    assert (
        duplicate_result.status
        is ExitReservationStatus.DUPLICATE_SUPPRESSED
    )

    assert pipeline.execution.order_count() == 1

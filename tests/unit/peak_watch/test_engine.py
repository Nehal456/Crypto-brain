import sys
from decimal import Decimal
from pathlib import Path

import pytest


PEAK_WATCH_APP = (
    Path(__file__).resolve().parents[3]
    / "services"
    / "peak-watch-engine"
    / "app"
)

sys.path.insert(
    0,
    str(PEAK_WATCH_APP),
)


from peak_watch.engine import PeakWatchEngine
from shared.domain.enums import (
    ExitReason,
    PositionState,
    ProtectionState,
    SignalPriority,
)
from shared.domain.position import Position


def create_position(
    position_id: str = "trade-001",
    symbol: str = "BTC/USDT",
) -> Position:
    return Position(
        position_id=position_id,
        symbol=symbol,
        entry_price=Decimal("100"),
        quantity=Decimal("1"),
        peak_price=Decimal("100"),
        current_price=Decimal("100"),
    )


def test_first_lower_tick_does_not_exit() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    engine.process_price(
        position,
        Decimal("120"),
    )

    signal = engine.process_price(
        position,
        Decimal("119.99"),
    )

    assert signal is None
    assert position.state is PositionState.OPEN

    assert (
        position.protection_state
        is ProtectionState.PEAK_WATCH
    )


def test_uptrend_resume_returns_to_run() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    engine.process_price(
        position,
        Decimal("120"),
    )

    engine.process_price(
        position,
        Decimal("119.99"),
    )

    signal = engine.process_price(
        position,
        Decimal("120.10"),
    )

    assert signal is None
    assert position.peak_price == Decimal("120.10")

    assert (
        position.protection_state
        is ProtectionState.RUN
    )


def test_exact_reasoning_sequence_keeps_winner_running() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    prices = (
        Decimal("105"),
        Decimal("110"),
        Decimal("120"),
        Decimal("119.99"),
        Decimal("120.10"),
        Decimal("121"),
        Decimal("125"),
    )

    signals = []

    for price in prices:
        signal = engine.process_price(
            position,
            price,
        )

        signals.append(signal)

    assert all(
        signal is None
        for signal in signals
    )

    assert position.peak_price == Decimal("125")
    assert position.state is PositionState.OPEN

    assert (
        position.protection_state
        is ProtectionState.RUN
    )


def test_confirmed_reversal_can_exit_before_one_percent() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    prices = (
        Decimal("125"),
        Decimal("124.95"),
        Decimal("124.85"),
        Decimal("124.65"),
        Decimal("124.35"),
    )

    signal = None

    for price in prices:
        signal = engine.process_price(
            position,
            price,
        )

        if signal is not None:
            break

    assert signal is not None

    assert (
        signal.reason
        is ExitReason.INTELLIGENT_PEAK_REVERSAL
    )

    assert signal.priority is SignalPriority.HIGH

    assert signal.trigger_price > Decimal("123.75")

    assert (
        position.state
        is PositionState.EXIT_SIGNALLED
    )


def test_hard_one_percent_exit_has_priority() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    engine.process_price(
        position,
        Decimal("125"),
    )

    signal = engine.process_price(
        position,
        Decimal("123.75"),
    )

    assert signal is not None

    assert (
        signal.reason
        is ExitReason.HARD_TRAILING_STOP
    )

    assert signal.priority is SignalPriority.CRITICAL
    assert signal.confidence == Decimal("1")

    assert (
        position.protection_state
        is ProtectionState.HARD_EXIT
    )


def test_closed_position_is_ignored() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    position.state = PositionState.CLOSED

    signal = engine.process_price(
        position,
        Decimal("90"),
    )

    assert signal is None


def test_price_history_is_isolated_per_position() -> None:
    engine = PeakWatchEngine()

    btc = create_position(
        position_id="btc-001",
        symbol="BTC/USDT",
    )

    eth = create_position(
        position_id="eth-001",
        symbol="ETH/USDT",
    )

    engine.process_price(
        btc,
        Decimal("120"),
    )

    engine.process_price(
        eth,
        Decimal("3000"),
    )

    engine.process_price(
        btc,
        Decimal("119.99"),
    )

    btc_evidence = (
        engine.calculate_reversal_evidence(
            btc
        )
    )

    assert (
        btc_evidence.downward_velocity
        < Decimal("0.1")
    )


def test_position_history_can_be_removed() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    engine.process_price(
        position,
        Decimal("120"),
    )

    assert (
        position.position_id
        in engine._price_histories
    )

    engine.remove_position_history(
        position.position_id
    )

    assert (
        position.position_id
        not in engine._price_histories
    )


def test_history_size_below_three_is_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="at least 3",
    ):
        PeakWatchEngine(
            history_size=2
        )

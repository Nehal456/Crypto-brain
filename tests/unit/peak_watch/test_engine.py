import sys
from datetime import datetime, timedelta, timezone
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
from shared.domain.market import PriceTick
from shared.domain.position import Position


BASE_TIME = datetime(
    2026,
    7,
    5,
    10,
    0,
    0,
    tzinfo=timezone.utc,
)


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


def create_tick(
    price: str,
    milliseconds: int,
    symbol: str = "BTC/USDT",
) -> PriceTick:
    return PriceTick(
        symbol=symbol,
        price=Decimal(price),
        timestamp=BASE_TIME
        + timedelta(milliseconds=milliseconds),
        source="test-exchange",
    )


def test_first_lower_tick_does_not_exit() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    engine.process_tick(
        position,
        create_tick("120", 0),
    )

    signal = engine.process_tick(
        position,
        create_tick("119.99", 100),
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

    engine.process_tick(
        position,
        create_tick("120", 0),
    )

    engine.process_tick(
        position,
        create_tick("119.99", 100),
    )

    signal = engine.process_tick(
        position,
        create_tick("120.10", 200),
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

    observations = (
        ("105", 0),
        ("110", 100),
        ("120", 200),
        ("119.99", 300),
        ("120.10", 400),
        ("121", 500),
        ("125", 600),
    )

    signals = []

    for price, milliseconds in observations:
        signal = engine.process_tick(
            position,
            create_tick(
                price,
                milliseconds,
            ),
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


def test_fast_collapse_creates_stronger_reversal_score() -> None:
    fast_engine = PeakWatchEngine()
    slow_engine = PeakWatchEngine()

    fast_position = create_position(
        position_id="fast-position"
    )

    slow_position = create_position(
        position_id="slow-position"
    )

    fast_ticks = (
        create_tick("125", 0),
        create_tick("124.95", 100),
        create_tick("124.85", 200),
    )

    slow_ticks = (
        create_tick("125", 0),
        create_tick("124.95", 300000),
        create_tick("124.85", 600000),
    )

    for tick in fast_ticks:
        fast_engine.process_tick(
            fast_position,
            tick,
        )

    for tick in slow_ticks:
        slow_engine.process_tick(
            slow_position,
            tick,
        )

    fast_evidence = (
        fast_engine.calculate_reversal_evidence(
            fast_position
        )
    )

    slow_evidence = (
        slow_engine.calculate_reversal_evidence(
            slow_position
        )
    )

    assert (
        fast_evidence.downward_velocity_per_second
        > slow_evidence.downward_velocity_per_second
    )

    assert (
        fast_evidence.reversal_score
        > slow_evidence.reversal_score
    )


def test_fast_collapse_can_exit_before_one_percent() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    observations = (
        ("125", 0),
        ("124.95", 100),
        ("124.85", 200),
        ("124.65", 300),
        ("124.35", 400),
    )

    signal = None

    for price, milliseconds in observations:
        signal = engine.process_tick(
            position,
            create_tick(
                price,
                milliseconds,
            ),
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


def test_slow_drift_does_not_receive_fast_collapse_score() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    observations = (
        ("125", 0),
        ("124.95", 300000),
        ("124.85", 600000),
    )

    for price, milliseconds in observations:
        signal = engine.process_tick(
            position,
            create_tick(
                price,
                milliseconds,
            ),
        )

    evidence = engine.calculate_reversal_evidence(
        position
    )

    assert signal is None

    assert (
        evidence.downward_velocity_per_second
        < Decimal("0.001")
    )

    assert (
        evidence.reversal_score
        < engine.REVERSAL_EXIT_THRESHOLD
    )


def test_hard_one_percent_exit_has_priority() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    engine.process_tick(
        position,
        create_tick("125", 0),
    )

    signal = engine.process_tick(
        position,
        create_tick("123.75", 100),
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


def test_symbol_mismatch_is_rejected() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    with pytest.raises(
        ValueError,
        match="does not match",
    ):
        engine.process_tick(
            position,
            create_tick(
                "3000",
                0,
                symbol="ETH/USDT",
            ),
        )


def test_duplicate_timestamp_is_rejected() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    engine.process_tick(
        position,
        create_tick("120", 100),
    )

    with pytest.raises(
        ValueError,
        match="strictly increasing",
    ):
        engine.process_tick(
            position,
            create_tick("119", 100),
        )


def test_out_of_order_timestamp_is_rejected() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    engine.process_tick(
        position,
        create_tick("120", 200),
    )

    with pytest.raises(
        ValueError,
        match="strictly increasing",
    ):
        engine.process_tick(
            position,
            create_tick("119", 100),
        )


def test_tick_history_is_isolated_per_position() -> None:
    engine = PeakWatchEngine()

    btc = create_position(
        position_id="btc-001",
        symbol="BTC/USDT",
    )

    eth = create_position(
        position_id="eth-001",
        symbol="ETH/USDT",
    )

    engine.process_tick(
        btc,
        create_tick(
            "120",
            0,
            symbol="BTC/USDT",
        ),
    )

    engine.process_tick(
        eth,
        create_tick(
            "3000",
            0,
            symbol="ETH/USDT",
        ),
    )

    engine.process_tick(
        btc,
        create_tick(
            "119.99",
            100,
            symbol="BTC/USDT",
        ),
    )

    btc_evidence = (
        engine.calculate_reversal_evidence(
            btc
        )
    )

    assert (
        btc_evidence.downward_velocity_per_second
        < Decimal("1")
    )


def test_position_history_can_be_removed() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    engine.process_tick(
        position,
        create_tick("120", 0),
    )

    assert (
        position.position_id
        in engine._tick_histories
    )

    engine.remove_position_history(
        position.position_id
    )

    assert (
        position.position_id
        not in engine._tick_histories
    )


def test_closed_position_is_ignored() -> None:
    engine = PeakWatchEngine()
    position = create_position()

    position.state = PositionState.CLOSED

    signal = engine.process_tick(
        position,
        create_tick("90", 0),
    )

    assert signal is None


def test_history_size_below_three_is_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="at least 3",
    ):
        PeakWatchEngine(
            history_size=2
        )


def test_evidence_only_mode_does_not_claim_intelligent_exit_authority() -> None:
    engine = PeakWatchEngine()
    position = create_position(
        position_id="evidence-only-position"
    )

    observations = (
        ("130", 0),
        ("129.90", 100),
        ("129.60", 200),
        ("129.00", 300),
    )

    signals = []

    for price, milliseconds in observations:
        signal = engine.process_tick(
            position,
            create_tick(
                price,
                milliseconds,
            ),
            allow_intelligent_exit=False,
        )

        signals.append(signal)

    evidence = (
        engine.calculate_reversal_evidence(
            position
        )
    )

    assert (
        evidence.reversal_score
        >= engine.REVERSAL_EXIT_THRESHOLD
    )

    assert all(
        signal is None
        for signal in signals
    )

    assert position.state is PositionState.OPEN

    assert (
        position.protection_state
        is ProtectionState.PEAK_WATCH
    )

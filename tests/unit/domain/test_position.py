from decimal import Decimal

import pytest

from shared.domain.enums import (
    PositionState,
    ProtectionState,
)
from shared.domain.position import Position


def create_position() -> Position:
    return Position(
        position_id="trade-001",
        symbol="BTC/USDT",
        entry_price=Decimal("100"),
        quantity=Decimal("1"),
        peak_price=Decimal("100"),
        current_price=Decimal("100"),
    )


def test_price_rise_updates_peak_and_keeps_run_state() -> None:
    position = create_position()

    position.update_price(Decimal("105"))
    position.update_price(Decimal("110"))
    position.update_price(Decimal("120"))

    assert position.peak_price == Decimal("120")
    assert position.current_price == Decimal("120")
    assert position.protection_state is ProtectionState.RUN


def test_first_lower_tick_enters_peak_watch_not_exit() -> None:
    position = create_position()

    position.update_price(Decimal("120"))
    position.update_price(Decimal("119.99"))

    assert position.peak_price == Decimal("120")
    assert position.current_price == Decimal("119.99")
    assert position.protection_state is ProtectionState.PEAK_WATCH
    assert position.state is PositionState.OPEN


def test_uptrend_resume_after_peak_watch_returns_to_run() -> None:
    position = create_position()

    position.update_price(Decimal("120"))
    position.update_price(Decimal("119.99"))

    assert position.protection_state is ProtectionState.PEAK_WATCH

    position.update_price(Decimal("120.10"))

    assert position.peak_price == Decimal("120.10")
    assert position.current_price == Decimal("120.10")
    assert position.protection_state is ProtectionState.RUN
    assert position.state is PositionState.OPEN


def test_exact_reasoning_sequence_does_not_exit_early() -> None:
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

    for price in prices:
        position.update_price(price)

    assert position.peak_price == Decimal("125")
    assert position.current_price == Decimal("125")
    assert position.protection_state is ProtectionState.RUN
    assert position.state is PositionState.OPEN


def test_lower_tick_after_new_peak_enters_peak_watch() -> None:
    position = create_position()

    prices = (
        Decimal("120"),
        Decimal("119.99"),
        Decimal("120.10"),
        Decimal("121"),
        Decimal("125"),
        Decimal("124.99"),
    )

    for price in prices:
        position.update_price(price)

    assert position.peak_price == Decimal("125")
    assert position.current_price == Decimal("124.99")
    assert position.protection_state is ProtectionState.PEAK_WATCH
    assert position.state is PositionState.OPEN


def test_hard_trailing_exit_price_is_one_percent_from_peak() -> None:
    position = create_position()

    position.update_price(Decimal("125"))

    assert position.hard_trailing_exit_price == Decimal("123.750")


@pytest.mark.parametrize(
    "invalid_trailing_percent",
    (
        Decimal("1.01"),
        Decimal("2"),
        Decimal("5"),
    ),
)
def test_position_rejects_trailing_distance_above_one_percent(
    invalid_trailing_percent: Decimal,
) -> None:
    with pytest.raises(
        ValueError,
        match="constitutional 1% maximum",
    ):
        Position(
            position_id="trade-001",
            symbol="BTC/USDT",
            entry_price=Decimal("100"),
            quantity=Decimal("1"),
            peak_price=Decimal("100"),
            current_price=Decimal("100"),
            trailing_percent=invalid_trailing_percent,
        )


def test_closed_position_cannot_continue_price_tracking() -> None:
    position = create_position()

    position.state = PositionState.CLOSED

    with pytest.raises(
        ValueError,
        match="only allowed for an open position",
    ):
        position.update_price(Decimal("110"))


def test_invalid_zero_price_is_rejected() -> None:
    position = create_position()

    with pytest.raises(
        ValueError,
        match="greater than zero",
    ):
        position.update_price(Decimal("0"))

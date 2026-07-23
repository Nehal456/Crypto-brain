from decimal import Decimal

from database.repositories.in_memory_position_repository import (
    InMemoryPositionRepository,
)
from shared.domain.enums import (
    PositionState,
    ProtectionState,
)
from shared.domain.position import Position


def make_position(position_id: str = "pos-1") -> Position:
    return Position(
        position_id=position_id,
        symbol="BTCUSDT",
        entry_price=Decimal("100"),
        quantity=Decimal("1"),
        peak_price=Decimal("100"),
        current_price=Decimal("100"),
        trailing_percent=Decimal("1.0"),
        state=PositionState.OPEN,
        protection_state=ProtectionState.RUN,
    )


def test_add_and_get_position() -> None:
    repo = InMemoryPositionRepository()
    position = make_position()

    repo.add(position)

    assert repo.get("pos-1") == position


def test_update_position() -> None:
    repo = InMemoryPositionRepository()

    original = make_position()
    repo.add(original)

    updated = Position(
        position_id="pos-1",
        symbol="BTCUSDT",
        entry_price=Decimal("100"),
        quantity=Decimal("1"),
        peak_price=Decimal("120"),
        current_price=Decimal("120"),
        trailing_percent=Decimal("1.0"),
        state=PositionState.OPEN,
        protection_state=ProtectionState.RUN,
    )

    repo.update(updated)

    assert repo.get("pos-1") == updated


def test_list_positions() -> None:
    repo = InMemoryPositionRepository()

    repo.add(make_position("pos-1"))
    repo.add(make_position("pos-2"))

    assert len(repo.list()) == 2


def test_remove_position() -> None:
    repo = InMemoryPositionRepository()

    repo.add(make_position())

    repo.remove("pos-1")

    assert repo.get("pos-1") is None


def test_clear_repository() -> None:
    repo = InMemoryPositionRepository()

    repo.add(make_position("pos-1"))
    repo.add(make_position("pos-2"))

    repo.clear()

    assert repo.list() == []

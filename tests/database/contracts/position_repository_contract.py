from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import Decimal

from shared.domain.enums import (
    PositionState,
    ProtectionState,
)
from shared.domain.position import Position


class PositionRepositoryContract(ABC):
    @abstractmethod
    def create_repository(self):
        """Return a fresh repository instance."""
        raise NotImplementedError

    def make_position(self, position_id: str = "pos-1") -> Position:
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

    def test_add_and_get(self):
        repo = self.create_repository()
        position = self.make_position()

        repo.add(position)

        assert repo.get(position.position_id) == position

    def test_update(self):
        repo = self.create_repository()

        position = self.make_position()
        repo.add(position)

        updated = self.make_position()
        updated.current_price = Decimal("110")
        updated.peak_price = Decimal("110")

        repo.update(updated)

        assert repo.get(updated.position_id).current_price == Decimal("110")

    def test_remove(self):
        repo = self.create_repository()

        position = self.make_position()

        repo.add(position)
        repo.remove(position.position_id)

        assert repo.get(position.position_id) is None

    def test_clear(self):
        repo = self.create_repository()

        repo.add(self.make_position("1"))
        repo.add(self.make_position("2"))

        repo.clear()

        assert repo.list() == []

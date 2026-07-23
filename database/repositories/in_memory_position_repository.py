from __future__ import annotations

from shared.domain.position import Position

from database.repositories.base import Repository


class InMemoryPositionRepository(Repository[Position]):
    """
    In-memory repository implementation for Position entities.
    """

    def __init__(self) -> None:
        self._positions: dict[str, Position] = {}

    def add(self, entity: Position) -> None:
        self._positions[entity.position_id] = entity

    def update(self, entity: Position) -> None:
        self._positions[entity.position_id] = entity

    def get(self, position_id: str) -> Position | None:
        return self._positions.get(position_id)

    def list(self) -> list[Position]:
        return list(self._positions.values())

    def remove(self, position_id: str) -> None:
        self._positions.pop(position_id, None)

    def clear(self) -> None:
        self._positions.clear()

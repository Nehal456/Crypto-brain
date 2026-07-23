from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar


T = TypeVar("T")


class Repository(ABC, Generic[T]):
    """
    Generic repository contract for aggregate roots.
    """

    @abstractmethod
    def add(self, entity: T) -> None:
        """Persist an entity."""
        raise NotImplementedError

    @abstractmethod
    def update(self, entity: T) -> None:
        """Update an existing entity."""
        raise NotImplementedError

    @abstractmethod
    def list(self) -> list[T]:
        """Return all entities."""
        raise NotImplementedError

    @abstractmethod
    def clear(self) -> None:
        """Remove every entity."""
        raise NotImplementedError

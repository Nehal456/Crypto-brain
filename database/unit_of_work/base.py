from __future__ import annotations

from abc import ABC, abstractmethod

from database.repositories.base import Repository
from shared.domain.position import Position


class UnitOfWork(ABC):
    """
    Coordinates repositories and transaction boundaries.
    """

    positions: Repository[Position]

    @abstractmethod
    def commit(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def rollback(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def __enter__(self) -> "UnitOfWork":
        raise NotImplementedError

    @abstractmethod
    def __exit__(
        self,
        exc_type,
        exc,
        tb,
    ) -> None:
        raise NotImplementedError

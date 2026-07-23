from __future__ import annotations

from sqlalchemy.orm import Session

from database.repositories.sqlalchemy_position_repository import (
    SqlAlchemyPositionRepository,
)
from database.unit_of_work.base import UnitOfWork


class SqlAlchemyUnitOfWork(UnitOfWork):
    """
    SQLAlchemy-backed Unit of Work.

    The session is injected to allow the caller to control
    session creation (API, CLI, worker, tests, etc.).
    """

    def __init__(self, session: Session) -> None:
        self._session = session
        self.positions = SqlAlchemyPositionRepository(session)

    def commit(self) -> None:
        self._session.commit()

    def rollback(self) -> None:
        self._session.rollback()

    def __enter__(self) -> "SqlAlchemyUnitOfWork":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if exc_type is None:
            self.commit()
        else:
            self.rollback()

        self._session.close()

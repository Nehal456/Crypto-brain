from __future__ import annotations

from sqlalchemy.orm import Session

from database.mappers.position_mapper import PositionMapper
from database.models.position import PositionModel
from shared.domain.position import Position


class SqlAlchemyPositionRepository:
    """
    SQLAlchemy implementation of the Position repository.

    The caller owns the Session and transaction lifecycle.
    """

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, entity: Position) -> None:
        self._session.add(
            PositionMapper.to_model(entity)
        )

    def update(self, entity: Position) -> None:
        model = self._session.get(
            PositionModel,
            entity.position_id,
        )

        if model is None:
            raise KeyError(
                f"Unknown position '{entity.position_id}'."
            )

        updated = PositionMapper.to_model(entity)

        for column in PositionModel.__table__.columns:
            if column.name != "position_id":
                setattr(
                    model,
                    column.name,
                    getattr(updated, column.name),
                )

    def get(
        self,
        position_id: str,
    ) -> Position | None:
        model = self._session.get(
            PositionModel,
            position_id,
        )

        if model is None:
            return None

        return PositionMapper.to_domain(model)

    def list(self) -> list[Position]:
        return [
            PositionMapper.to_domain(model)
            for model in self._session.query(
                PositionModel
            ).all()
        ]

    def remove(
        self,
        position_id: str,
    ) -> None:
        model = self._session.get(
            PositionModel,
            position_id,
        )

        if model is not None:
            self._session.delete(model)

    def clear(self) -> None:
        self._session.query(
            PositionModel
        ).delete()

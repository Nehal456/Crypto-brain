from __future__ import annotations

from database.models.position import PositionModel
from shared.domain.position import Position


class PositionMapper:
    """Maps between Position domain objects and PositionModel ORM entities."""

    @staticmethod
    def to_model(position: Position) -> PositionModel:
        return PositionModel(
            position_id=position.position_id,
            symbol=position.symbol,
            entry_price=position.entry_price,
            quantity=position.quantity,
            peak_price=position.peak_price,
            current_price=position.current_price,
            trailing_percent=position.trailing_percent,
            state=position.state,
            protection_state=position.protection_state,
        )

    @staticmethod
    def to_domain(model: PositionModel) -> Position:
        return Position(
            position_id=model.position_id,
            symbol=model.symbol,
            entry_price=model.entry_price,
            quantity=model.quantity,
            peak_price=model.peak_price,
            current_price=model.current_price,
            trailing_percent=model.trailing_percent,
            state=model.state,
            protection_state=model.protection_state,
        )

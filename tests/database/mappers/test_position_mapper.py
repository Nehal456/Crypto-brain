from decimal import Decimal

from database.mappers.position_mapper import PositionMapper
from shared.domain.enums import (
    PositionState,
    ProtectionState,
)
from shared.domain.position import Position


def test_position_round_trip() -> None:
    position = Position(
        position_id="pos-1",
        symbol="BTCUSDT",
        entry_price=Decimal("100"),
        quantity=Decimal("1"),
        peak_price=Decimal("110"),
        current_price=Decimal("108"),
        trailing_percent=Decimal("1.0"),
        state=PositionState.OPEN,
        protection_state=ProtectionState.RUN,
    )

    model = PositionMapper.to_model(position)
    restored = PositionMapper.to_domain(model)

    assert restored == position

from __future__ import annotations

from decimal import Decimal

from sqlalchemy import Enum, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from database.metadata import Base
from shared.domain.enums import (
    PositionState,
    ProtectionState,
)


class PositionModel(Base):
    __tablename__ = "positions"

    position_id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True,
    )

    symbol: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
    )

    entry_price: Mapped[Decimal] = mapped_column(
        Numeric(20, 8),
        nullable=False,
    )

    quantity: Mapped[Decimal] = mapped_column(
        Numeric(20, 8),
        nullable=False,
    )

    peak_price: Mapped[Decimal] = mapped_column(
        Numeric(20, 8),
        nullable=False,
    )

    current_price: Mapped[Decimal] = mapped_column(
        Numeric(20, 8),
        nullable=False,
    )

    trailing_percent: Mapped[Decimal] = mapped_column(
        Numeric(10, 4),
        nullable=False,
    )

    state: Mapped[PositionState] = mapped_column(
        Enum(PositionState),
        nullable=False,
    )

    protection_state: Mapped[ProtectionState] = mapped_column(
        Enum(ProtectionState),
        nullable=False,
    )

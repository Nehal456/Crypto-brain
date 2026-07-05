from dataclasses import dataclass
from decimal import Decimal

from shared.domain.enums import (
    PositionState,
    ProtectionState,
)


@dataclass(slots=True)
class Position:
    position_id: str
    symbol: str
    entry_price: Decimal
    quantity: Decimal
    peak_price: Decimal
    current_price: Decimal
    trailing_percent: Decimal = Decimal("1.0")
    state: PositionState = PositionState.OPEN
    protection_state: ProtectionState = ProtectionState.RUN

    MAX_TRAILING_PERCENT = Decimal("1.0")

    def __post_init__(self) -> None:
        if not self.position_id.strip():
            raise ValueError("Position ID cannot be empty.")

        if not self.symbol.strip():
            raise ValueError("Position symbol cannot be empty.")

        if self.entry_price <= Decimal("0"):
            raise ValueError(
                "Entry price must be greater than zero."
            )

        if self.quantity <= Decimal("0"):
            raise ValueError(
                "Quantity must be greater than zero."
            )

        if self.current_price <= Decimal("0"):
            raise ValueError(
                "Current price must be greater than zero."
            )

        if self.peak_price < self.entry_price:
            raise ValueError(
                "Peak price cannot be below the entry price."
            )

        if self.trailing_percent <= Decimal("0"):
            raise ValueError(
                "Trailing percent must be greater than zero."
            )

        if self.trailing_percent > self.MAX_TRAILING_PERCENT:
            raise ValueError(
                "Trailing percent cannot exceed "
                "the constitutional 1% maximum."
            )

    @property
    def hard_trailing_exit_price(self) -> Decimal:
        trailing_fraction = (
            self.trailing_percent / Decimal("100")
        )

        return self.peak_price * (
            Decimal("1") - trailing_fraction
        )

    @property
    def peak_drawdown_percent(self) -> Decimal:
        if self.current_price >= self.peak_price:
            return Decimal("0")

        drawdown = (
            self.peak_price - self.current_price
        ) / self.peak_price

        return drawdown * Decimal("100")

    @property
    def unrealized_pnl_percent(self) -> Decimal:
        pnl = (
            self.current_price - self.entry_price
        ) / self.entry_price

        return pnl * Decimal("100")

    def update_price(
        self,
        price: Decimal,
    ) -> None:
        if self.state is not PositionState.OPEN:
            raise ValueError(
                "Price tracking is only allowed "
                "for an open position."
            )

        if price <= Decimal("0"):
            raise ValueError(
                "Price must be greater than zero."
            )

        self.current_price = price

        if price > self.peak_price:
            self.peak_price = price
            self.protection_state = ProtectionState.RUN
            return

        if price < self.peak_price:
            self.protection_state = ProtectionState.PEAK_WATCH

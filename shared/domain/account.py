from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class TradingAccount:
    balance: Decimal
    equity: Decimal
    available_margin: Decimal
    open_positions: int

    def __post_init__(self) -> None:
        if self.balance < Decimal("0"):
            raise ValueError("balance must be non-negative.")

        if self.equity < Decimal("0"):
            raise ValueError("equity must be non-negative.")

        if self.available_margin < Decimal("0"):
            raise ValueError("available_margin must be non-negative.")

        if self.open_positions < 0:
            raise ValueError("open_positions must be non-negative.")

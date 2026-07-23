from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Portfolio:
    total_equity: Decimal
    used_margin: Decimal
    unrealized_pnl: Decimal
    open_positions: int
    total_exposure: Decimal

    def __post_init__(self) -> None:
        if self.total_equity < 0:
            raise ValueError("total_equity must be non-negative.")

        if self.used_margin < 0:
            raise ValueError("used_margin must be non-negative.")

        if self.open_positions < 0:
            raise ValueError("open_positions must be non-negative.")

        if self.total_exposure < 0:
            raise ValueError("total_exposure must be non-negative.")

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum


class WhaleTradeSide(Enum):
    BUY = "BUY"
    SELL = "SELL"


@dataclass(frozen=True)
class WhaleTrade:
    symbol: str
    quantity: Decimal
    price: Decimal
    side: WhaleTradeSide
    timestamp: datetime
    source: str

    def __post_init__(self) -> None:
        if not self.symbol.strip():
            raise ValueError(
                "symbol must not be empty."
            )

        if self.quantity <= Decimal("0"):
            raise ValueError(
                "quantity must be greater than zero."
            )

        if self.price <= Decimal("0"):
            raise ValueError(
                "price must be greater than zero."
            )

        if not self.source.strip():
            raise ValueError(
                "source must not be empty."
            )

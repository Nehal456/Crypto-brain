from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class PriceTick:
    symbol: str
    price: Decimal
    timestamp: datetime
    source: str

    def __post_init__(self) -> None:
        if not self.symbol.strip():
            raise ValueError(
                "Price tick symbol cannot be empty."
            )

        if self.price <= Decimal("0"):
            raise ValueError(
                "Price tick must be greater than zero."
            )

        if not self.source.strip():
            raise ValueError(
                "Price tick source cannot be empty."
            )

        if self.timestamp.tzinfo is None:
            raise ValueError(
                "Price tick timestamp must be timezone-aware."
            )

    @classmethod
    def now(
        cls,
        symbol: str,
        price: Decimal,
        source: str,
    ) -> "PriceTick":
        return cls(
            symbol=symbol,
            price=price,
            timestamp=datetime.now(timezone.utc),
            source=source,
        )

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum


class TradeSide(StrEnum):
    BUY = "BUY"
    SELL = "SELL"


@dataclass(frozen=True, slots=True)
class OrderBookSnapshot:
    symbol: str
    best_bid: Decimal
    best_ask: Decimal
    bid_depth: Decimal
    ask_depth: Decimal
    timestamp: datetime
    source: str

    def __post_init__(self) -> None:
        if not self.symbol.strip():
            raise ValueError(
                "Order book symbol cannot be empty."
            )

        if self.best_bid <= Decimal("0"):
            raise ValueError(
                "Best bid must be greater than zero."
            )

        if self.best_ask <= Decimal("0"):
            raise ValueError(
                "Best ask must be greater than zero."
            )

        if self.best_ask <= self.best_bid:
            raise ValueError(
                "Best ask must be greater than best bid."
            )

        if self.bid_depth < Decimal("0"):
            raise ValueError(
                "Bid depth cannot be negative."
            )

        if self.ask_depth < Decimal("0"):
            raise ValueError(
                "Ask depth cannot be negative."
            )

        if self.timestamp.tzinfo is None:
            raise ValueError(
                "Order book timestamp must be timezone-aware."
            )

        if not self.source.strip():
            raise ValueError(
                "Order book source cannot be empty."
            )

    @property
    def midpoint(self) -> Decimal:
        return (
            self.best_bid + self.best_ask
        ) / Decimal("2")

    @property
    def spread_percent(self) -> Decimal:
        return (
            (self.best_ask - self.best_bid)
            / self.midpoint
            * Decimal("100")
        )

    @property
    def imbalance(self) -> Decimal:
        total_depth = (
            self.bid_depth + self.ask_depth
        )

        if total_depth == Decimal("0"):
            return Decimal("0")

        return (
            self.bid_depth - self.ask_depth
        ) / total_depth


@dataclass(frozen=True, slots=True)
class MarketTrade:
    symbol: str
    price: Decimal
    quantity: Decimal
    side: TradeSide
    timestamp: datetime
    source: str

    def __post_init__(self) -> None:
        if not self.symbol.strip():
            raise ValueError(
                "Trade symbol cannot be empty."
            )

        if self.price <= Decimal("0"):
            raise ValueError(
                "Trade price must be greater than zero."
            )

        if self.quantity <= Decimal("0"):
            raise ValueError(
                "Trade quantity must be greater than zero."
            )

        if self.timestamp.tzinfo is None:
            raise ValueError(
                "Trade timestamp must be timezone-aware."
            )

        if not self.source.strip():
            raise ValueError(
                "Trade source cannot be empty."
            )

    @property
    def notional(self) -> Decimal:
        return self.price * self.quantity


@dataclass(frozen=True, slots=True)
class ExchangePrice:
    symbol: str
    price: Decimal
    timestamp: datetime
    source: str

    def __post_init__(self) -> None:
        if not self.symbol.strip():
            raise ValueError(
                "Exchange price symbol cannot be empty."
            )

        if self.price <= Decimal("0"):
            raise ValueError(
                "Exchange price must be greater than zero."
            )

        if self.timestamp.tzinfo is None:
            raise ValueError(
                "Exchange price timestamp must be timezone-aware."
            )

        if not self.source.strip():
            raise ValueError(
                "Exchange price source cannot be empty."
            )

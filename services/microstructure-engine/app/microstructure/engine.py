from collections import deque
from dataclasses import dataclass
from decimal import Decimal

from shared.domain.microstructure import (
    ExchangePrice,
    MarketTrade,
    OrderBookSnapshot,
    TradeSide,
)


@dataclass(frozen=True, slots=True)
class MicrostructureEvidence:
    order_book_imbalance: Decimal
    bid_depletion_percent: Decimal
    spread_expansion_percent: Decimal
    aggressive_sell_ratio: Decimal
    large_sell_trade_ratio: Decimal
    cross_exchange_divergence_percent: Decimal
    danger_score: Decimal


class MicrostructureEngine:
    """Detect short-horizon market structure danger."""

    DANGER_THRESHOLD = Decimal("0.75")

    IMBALANCE_WEIGHT = Decimal("0.20")
    BID_DEPLETION_WEIGHT = Decimal("0.20")
    SPREAD_WEIGHT = Decimal("0.15")
    SELL_FLOW_WEIGHT = Decimal("0.20")
    LARGE_SELL_WEIGHT = Decimal("0.15")
    DIVERGENCE_WEIGHT = Decimal("0.10")

    NEGATIVE_IMBALANCE_FULL_SCORE_AT = Decimal("0.60")
    BID_DEPLETION_FULL_SCORE_AT = Decimal("60")
    SPREAD_EXPANSION_FULL_SCORE_AT = Decimal("200")
    SELL_FLOW_FULL_SCORE_AT = Decimal("0.85")
    LARGE_SELL_FULL_SCORE_AT = Decimal("0.60")
    DIVERGENCE_FULL_SCORE_AT = Decimal("0.50")

    LARGE_TRADE_MULTIPLIER = Decimal("3")

    def __init__(
        self,
        history_size: int = 100,
    ) -> None:
        if history_size < 3:
            raise ValueError(
                "Microstructure history size must be at least 3."
            )

        self._history_size = history_size

        self._order_books: dict[
            str,
            deque[OrderBookSnapshot],
        ] = {}

        self._trades: dict[
            str,
            deque[MarketTrade],
        ] = {}

        self._exchange_prices: dict[
            str,
            dict[str, ExchangePrice],
        ] = {}

    def ingest_order_book(
        self,
        snapshot: OrderBookSnapshot,
    ) -> None:
        history = self._get_order_book_history(
            snapshot.symbol
        )

        self._validate_timestamp_order(
            history,
            snapshot.timestamp,
        )

        history.append(snapshot)

    def ingest_trade(
        self,
        trade: MarketTrade,
    ) -> None:
        history = self._get_trade_history(
            trade.symbol
        )

        self._validate_timestamp_order(
            history,
            trade.timestamp,
        )

        history.append(trade)

    def ingest_exchange_price(
        self,
        exchange_price: ExchangePrice,
    ) -> None:
        symbol_prices = self._exchange_prices.setdefault(
            exchange_price.symbol,
            {},
        )

        existing = symbol_prices.get(
            exchange_price.source
        )

        if (
            existing is not None
            and exchange_price.timestamp
            <= existing.timestamp
        ):
            raise ValueError(
                "Exchange prices must arrive in strictly "
                "increasing timestamp order per source."
            )

        symbol_prices[
            exchange_price.source
        ] = exchange_price

    def calculate_evidence(
        self,
        symbol: str,
    ) -> MicrostructureEvidence:
        order_book_imbalance = (
            self._calculate_order_book_imbalance(
                symbol
            )
        )

        bid_depletion_percent = (
            self._calculate_bid_depletion_percent(
                symbol
            )
        )

        spread_expansion_percent = (
            self._calculate_spread_expansion_percent(
                symbol
            )
        )

        aggressive_sell_ratio = (
            self._calculate_aggressive_sell_ratio(
                symbol
            )
        )

        large_sell_trade_ratio = (
            self._calculate_large_sell_trade_ratio(
                symbol
            )
        )

        cross_exchange_divergence_percent = (
            self._calculate_cross_exchange_divergence_percent(
                symbol
            )
        )

        imbalance_score = self._normalize(
            max(
                -order_book_imbalance,
                Decimal("0"),
            ),
            self.NEGATIVE_IMBALANCE_FULL_SCORE_AT,
        )

        bid_depletion_score = self._normalize(
            bid_depletion_percent,
            self.BID_DEPLETION_FULL_SCORE_AT,
        )

        spread_score = self._normalize(
            spread_expansion_percent,
            self.SPREAD_EXPANSION_FULL_SCORE_AT,
        )

        sell_flow_score = self._normalize(
            aggressive_sell_ratio,
            self.SELL_FLOW_FULL_SCORE_AT,
        )

        large_sell_score = self._normalize(
            large_sell_trade_ratio,
            self.LARGE_SELL_FULL_SCORE_AT,
        )

        divergence_score = self._normalize(
            cross_exchange_divergence_percent,
            self.DIVERGENCE_FULL_SCORE_AT,
        )

        danger_score = (
            imbalance_score * self.IMBALANCE_WEIGHT
            + bid_depletion_score * self.BID_DEPLETION_WEIGHT
            + spread_score * self.SPREAD_WEIGHT
            + sell_flow_score * self.SELL_FLOW_WEIGHT
            + large_sell_score * self.LARGE_SELL_WEIGHT
            + divergence_score * self.DIVERGENCE_WEIGHT
        )

        return MicrostructureEvidence(
            order_book_imbalance=order_book_imbalance,
            bid_depletion_percent=bid_depletion_percent,
            spread_expansion_percent=spread_expansion_percent,
            aggressive_sell_ratio=aggressive_sell_ratio,
            large_sell_trade_ratio=large_sell_trade_ratio,
            cross_exchange_divergence_percent=(
                cross_exchange_divergence_percent
            ),
            danger_score=danger_score,
        )

    def is_dangerous(
        self,
        symbol: str,
    ) -> bool:
        evidence = self.calculate_evidence(
            symbol
        )

        return (
            evidence.danger_score
            >= self.DANGER_THRESHOLD
        )

    def _calculate_order_book_imbalance(
        self,
        symbol: str,
    ) -> Decimal:
        history = self._order_books.get(symbol)

        if not history:
            return Decimal("0")

        return history[-1].imbalance

    def _calculate_bid_depletion_percent(
        self,
        symbol: str,
    ) -> Decimal:
        history = self._order_books.get(symbol)

        if history is None or len(history) < 2:
            return Decimal("0")

        previous_depth = history[-2].bid_depth
        current_depth = history[-1].bid_depth

        if (
            previous_depth <= Decimal("0")
            or current_depth >= previous_depth
        ):
            return Decimal("0")

        return (
            (previous_depth - current_depth)
            / previous_depth
            * Decimal("100")
        )

    def _calculate_spread_expansion_percent(
        self,
        symbol: str,
    ) -> Decimal:
        history = self._order_books.get(symbol)

        if history is None or len(history) < 2:
            return Decimal("0")

        previous_spread = history[-2].spread_percent
        current_spread = history[-1].spread_percent

        if (
            previous_spread <= Decimal("0")
            or current_spread <= previous_spread
        ):
            return Decimal("0")

        return (
            (current_spread - previous_spread)
            / previous_spread
            * Decimal("100")
        )

    def _calculate_aggressive_sell_ratio(
        self,
        symbol: str,
    ) -> Decimal:
        trades = self._trades.get(symbol)

        if not trades:
            return Decimal("0")

        total_notional = sum(
            (
                trade.notional
                for trade in trades
            ),
            Decimal("0"),
        )

        if total_notional <= Decimal("0"):
            return Decimal("0")

        sell_notional = sum(
            (
                trade.notional
                for trade in trades
                if trade.side is TradeSide.SELL
            ),
            Decimal("0"),
        )

        return sell_notional / total_notional

    def _calculate_large_sell_trade_ratio(
        self,
        symbol: str,
    ) -> Decimal:
        trades = self._trades.get(symbol)

        if not trades:
            return Decimal("0")

        notionals = [
            trade.notional
            for trade in trades
        ]

        average_notional = (
            sum(
                notionals,
                Decimal("0"),
            )
            / Decimal(len(notionals))
        )

        large_trade_threshold = (
            average_notional
            * self.LARGE_TRADE_MULTIPLIER
        )

        large_trades = [
            trade
            for trade in trades
            if trade.notional
            >= large_trade_threshold
        ]

        if not large_trades:
            return Decimal("0")

        large_sell_count = sum(
            1
            for trade in large_trades
            if trade.side is TradeSide.SELL
        )

        return (
            Decimal(large_sell_count)
            / Decimal(len(large_trades))
        )

    def _calculate_cross_exchange_divergence_percent(
        self,
        symbol: str,
    ) -> Decimal:
        prices = self._exchange_prices.get(symbol)

        if prices is None or len(prices) < 2:
            return Decimal("0")

        values = [
            item.price
            for item in prices.values()
        ]

        minimum_price = min(values)
        maximum_price = max(values)

        midpoint = (
            minimum_price + maximum_price
        ) / Decimal("2")

        if midpoint <= Decimal("0"):
            return Decimal("0")

        return (
            (maximum_price - minimum_price)
            / midpoint
            * Decimal("100")
        )

    def _get_order_book_history(
        self,
        symbol: str,
    ) -> deque[OrderBookSnapshot]:
        if symbol not in self._order_books:
            self._order_books[symbol] = deque(
                maxlen=self._history_size
            )

        return self._order_books[symbol]

    def _get_trade_history(
        self,
        symbol: str,
    ) -> deque[MarketTrade]:
        if symbol not in self._trades:
            self._trades[symbol] = deque(
                maxlen=self._history_size
            )

        return self._trades[symbol]

    @staticmethod
    def _validate_timestamp_order(
        history: deque,
        timestamp,
    ) -> None:
        if not history:
            return

        if timestamp <= history[-1].timestamp:
            raise ValueError(
                "Market observations must arrive in strictly "
                "increasing timestamp order."
            )

    @staticmethod
    def _normalize(
        value: Decimal,
        full_score_at: Decimal,
    ) -> Decimal:
        if value <= Decimal("0"):
            return Decimal("0")

        return min(
            value / full_score_at,
            Decimal("1"),
        )

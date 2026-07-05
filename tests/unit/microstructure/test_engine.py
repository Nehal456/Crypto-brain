import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

import pytest


MICROSTRUCTURE_APP = (
    Path(__file__).resolve().parents[3]
    / "services"
    / "microstructure-engine"
    / "app"
)

sys.path.insert(
    0,
    str(MICROSTRUCTURE_APP),
)


from microstructure.engine import MicrostructureEngine
from shared.domain.microstructure import (
    ExchangePrice,
    MarketTrade,
    OrderBookSnapshot,
    TradeSide,
)


BASE_TIME = datetime(
    2026,
    7,
    5,
    10,
    0,
    0,
    tzinfo=timezone.utc,
)


def order_book(
    *,
    best_bid: str,
    best_ask: str,
    bid_depth: str,
    ask_depth: str,
    milliseconds: int,
    symbol: str = "BTC/USDT",
) -> OrderBookSnapshot:
    return OrderBookSnapshot(
        symbol=symbol,
        best_bid=Decimal(best_bid),
        best_ask=Decimal(best_ask),
        bid_depth=Decimal(bid_depth),
        ask_depth=Decimal(ask_depth),
        timestamp=BASE_TIME
        + timedelta(milliseconds=milliseconds),
        source="test-exchange",
    )


def market_trade(
    *,
    price: str,
    quantity: str,
    side: TradeSide,
    milliseconds: int,
    symbol: str = "BTC/USDT",
) -> MarketTrade:
    return MarketTrade(
        symbol=symbol,
        price=Decimal(price),
        quantity=Decimal(quantity),
        side=side,
        timestamp=BASE_TIME
        + timedelta(milliseconds=milliseconds),
        source="test-exchange",
    )


def exchange_price(
    *,
    price: str,
    source: str,
    milliseconds: int,
    symbol: str = "BTC/USDT",
) -> ExchangePrice:
    return ExchangePrice(
        symbol=symbol,
        price=Decimal(price),
        timestamp=BASE_TIME
        + timedelta(milliseconds=milliseconds),
        source=source,
    )


def test_balanced_order_book_has_neutral_imbalance() -> None:
    engine = MicrostructureEngine()

    engine.ingest_order_book(
        order_book(
            best_bid="124.99",
            best_ask="125.01",
            bid_depth="1000",
            ask_depth="1000",
            milliseconds=0,
        )
    )

    evidence = engine.calculate_evidence(
        "BTC/USDT"
    )

    assert (
        evidence.order_book_imbalance
        == Decimal("0")
    )


def test_sell_heavy_order_book_has_negative_imbalance() -> None:
    engine = MicrostructureEngine()

    engine.ingest_order_book(
        order_book(
            best_bid="124.99",
            best_ask="125.01",
            bid_depth="250",
            ask_depth="1000",
            milliseconds=0,
        )
    )

    evidence = engine.calculate_evidence(
        "BTC/USDT"
    )

    assert (
        evidence.order_book_imbalance
        == Decimal("-0.6")
    )


def test_bid_liquidity_depletion_is_detected() -> None:
    engine = MicrostructureEngine()

    engine.ingest_order_book(
        order_book(
            best_bid="124.99",
            best_ask="125.01",
            bid_depth="1000",
            ask_depth="1000",
            milliseconds=0,
        )
    )

    engine.ingest_order_book(
        order_book(
            best_bid="124.98",
            best_ask="125.02",
            bid_depth="250",
            ask_depth="1000",
            milliseconds=100,
        )
    )

    evidence = engine.calculate_evidence(
        "BTC/USDT"
    )

    assert (
        evidence.bid_depletion_percent
        == Decimal("75")
    )


def test_spread_expansion_is_detected() -> None:
    engine = MicrostructureEngine()

    engine.ingest_order_book(
        order_book(
            best_bid="124.995",
            best_ask="125.005",
            bid_depth="1000",
            ask_depth="1000",
            milliseconds=0,
        )
    )

    engine.ingest_order_book(
        order_book(
            best_bid="124.975",
            best_ask="125.025",
            bid_depth="1000",
            ask_depth="1000",
            milliseconds=100,
        )
    )

    evidence = engine.calculate_evidence(
        "BTC/USDT"
    )

    assert (
        evidence.spread_expansion_percent
        == Decimal("400")
    )


def test_aggressive_sell_flow_is_detected() -> None:
    engine = MicrostructureEngine()

    engine.ingest_trade(
        market_trade(
            price="125",
            quantity="1",
            side=TradeSide.BUY,
            milliseconds=0,
        )
    )

    engine.ingest_trade(
        market_trade(
            price="125",
            quantity="9",
            side=TradeSide.SELL,
            milliseconds=100,
        )
    )

    evidence = engine.calculate_evidence(
        "BTC/USDT"
    )

    assert (
        evidence.aggressive_sell_ratio
        == Decimal("0.9")
    )


def test_large_sell_trade_anomaly_is_detected() -> None:
    engine = MicrostructureEngine()

    trades = (
        ("125", "1", TradeSide.BUY, 0),
        ("125", "1", TradeSide.BUY, 100),
        ("125", "1", TradeSide.SELL, 200),
        ("125", "1", TradeSide.BUY, 300),
        ("125", "10", TradeSide.SELL, 400),
    )

    for price, quantity, side, milliseconds in trades:
        engine.ingest_trade(
            market_trade(
                price=price,
                quantity=quantity,
                side=side,
                milliseconds=milliseconds,
            )
        )

    evidence = engine.calculate_evidence(
        "BTC/USDT"
    )

    assert (
        evidence.large_sell_trade_ratio
        == Decimal("1")
    )


def test_cross_exchange_divergence_is_detected() -> None:
    engine = MicrostructureEngine()

    engine.ingest_exchange_price(
        exchange_price(
            price="125",
            source="exchange-a",
            milliseconds=0,
        )
    )

    engine.ingest_exchange_price(
        exchange_price(
            price="124",
            source="exchange-b",
            milliseconds=0,
        )
    )

    evidence = engine.calculate_evidence(
        "BTC/USDT"
    )

    assert (
        evidence.cross_exchange_divergence_percent
        > Decimal("0.5")
    )


def test_combined_market_structure_danger_crosses_threshold() -> None:
    engine = MicrostructureEngine()

    engine.ingest_order_book(
        order_book(
            best_bid="124.995",
            best_ask="125.005",
            bid_depth="1000",
            ask_depth="500",
            milliseconds=0,
        )
    )

    engine.ingest_order_book(
        order_book(
            best_bid="124.95",
            best_ask="125.05",
            bid_depth="200",
            ask_depth="1200",
            milliseconds=100,
        )
    )

    trades = (
        ("125", "1", TradeSide.BUY, 200),
        ("124.99", "1", TradeSide.SELL, 300),
        ("124.98", "1", TradeSide.SELL, 400),
        ("124.97", "1", TradeSide.SELL, 500),
        ("124.96", "10", TradeSide.SELL, 600),
    )

    for price, quantity, side, milliseconds in trades:
        engine.ingest_trade(
            market_trade(
                price=price,
                quantity=quantity,
                side=side,
                milliseconds=milliseconds,
            )
        )

    engine.ingest_exchange_price(
        exchange_price(
            price="125",
            source="exchange-a",
            milliseconds=700,
        )
    )

    engine.ingest_exchange_price(
        exchange_price(
            price="124",
            source="exchange-b",
            milliseconds=700,
        )
    )

    evidence = engine.calculate_evidence(
        "BTC/USDT"
    )

    assert (
        evidence.danger_score
        >= engine.DANGER_THRESHOLD
    )

    assert engine.is_dangerous(
        "BTC/USDT"
    ) is True


def test_normal_market_does_not_trigger_danger() -> None:
    engine = MicrostructureEngine()

    engine.ingest_order_book(
        order_book(
            best_bid="124.99",
            best_ask="125.01",
            bid_depth="1000",
            ask_depth="950",
            milliseconds=0,
        )
    )

    engine.ingest_order_book(
        order_book(
            best_bid="125.00",
            best_ask="125.02",
            bid_depth="1050",
            ask_depth="1000",
            milliseconds=100,
        )
    )

    engine.ingest_trade(
        market_trade(
            price="125",
            quantity="1",
            side=TradeSide.BUY,
            milliseconds=200,
        )
    )

    engine.ingest_trade(
        market_trade(
            price="125.01",
            quantity="1",
            side=TradeSide.SELL,
            milliseconds=300,
        )
    )

    evidence = engine.calculate_evidence(
        "BTC/USDT"
    )

    assert (
        evidence.danger_score
        < engine.DANGER_THRESHOLD
    )

    assert engine.is_dangerous(
        "BTC/USDT"
    ) is False


def test_duplicate_order_book_timestamp_is_rejected() -> None:
    engine = MicrostructureEngine()

    engine.ingest_order_book(
        order_book(
            best_bid="124.99",
            best_ask="125.01",
            bid_depth="1000",
            ask_depth="1000",
            milliseconds=100,
        )
    )

    with pytest.raises(
        ValueError,
        match="strictly increasing",
    ):
        engine.ingest_order_book(
            order_book(
                best_bid="124.98",
                best_ask="125.02",
                bid_depth="900",
                ask_depth="1100",
                milliseconds=100,
            )
        )


def test_duplicate_trade_timestamp_is_rejected() -> None:
    engine = MicrostructureEngine()

    engine.ingest_trade(
        market_trade(
            price="125",
            quantity="1",
            side=TradeSide.BUY,
            milliseconds=100,
        )
    )

    with pytest.raises(
        ValueError,
        match="strictly increasing",
    ):
        engine.ingest_trade(
            market_trade(
                price="124.99",
                quantity="1",
                side=TradeSide.SELL,
                milliseconds=100,
            )
        )


def test_exchange_price_order_is_checked_per_source() -> None:
    engine = MicrostructureEngine()

    engine.ingest_exchange_price(
        exchange_price(
            price="125",
            source="exchange-a",
            milliseconds=200,
        )
    )

    with pytest.raises(
        ValueError,
        match="strictly increasing",
    ):
        engine.ingest_exchange_price(
            exchange_price(
                price="124",
                source="exchange-a",
                milliseconds=100,
            )
        )


def test_symbol_histories_are_isolated() -> None:
    engine = MicrostructureEngine()

    engine.ingest_order_book(
        order_book(
            best_bid="124.99",
            best_ask="125.01",
            bid_depth="100",
            ask_depth="1000",
            milliseconds=0,
            symbol="BTC/USDT",
        )
    )

    engine.ingest_order_book(
        order_book(
            best_bid="2999",
            best_ask="3001",
            bid_depth="1000",
            ask_depth="1000",
            milliseconds=0,
            symbol="ETH/USDT",
        )
    )

    btc_evidence = engine.calculate_evidence(
        "BTC/USDT"
    )

    eth_evidence = engine.calculate_evidence(
        "ETH/USDT"
    )

    assert (
        btc_evidence.order_book_imbalance
        < Decimal("0")
    )

    assert (
        eth_evidence.order_book_imbalance
        == Decimal("0")
    )


def test_history_size_below_three_is_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="at least 3",
    ):
        MicrostructureEngine(
            history_size=2
        )

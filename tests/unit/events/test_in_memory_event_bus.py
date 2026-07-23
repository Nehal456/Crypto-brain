from shared.events.event import DomainEvent
from shared.events.in_memory_event_bus import InMemoryEventBus


def test_publish_event() -> None:
    bus = InMemoryEventBus()

    event = DomainEvent(
        event_id="evt-1",
        correlation_id="trade-1",
        event_type="TradeApproved",
        source="risk-engine",
        payload={"symbol": "BTCUSDT"},
    )

    bus.publish(event)

    assert len(bus.events) == 1
    assert bus.events[0].correlation_id == "trade-1"
    assert bus.events[0].event_type == "TradeApproved"


def test_clear_events() -> None:
    bus = InMemoryEventBus()

    bus.publish(
        DomainEvent(
            event_id="evt-1",
            correlation_id="trade-1",
            event_type="Example",
            source="test",
        )
    )

    bus.clear()

    assert bus.events == []

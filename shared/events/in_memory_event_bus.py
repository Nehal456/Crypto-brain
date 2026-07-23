from __future__ import annotations

from shared.events.event import DomainEvent
from shared.events.event_bus import EventBus


class InMemoryEventBus(EventBus):
    def __init__(self) -> None:
        self._events: list[DomainEvent] = []

    def publish(self, event: DomainEvent) -> None:
        self._events.append(event)

    @property
    def events(self) -> list[DomainEvent]:
        return list(self._events)

    def clear(self) -> None:
        self._events.clear()

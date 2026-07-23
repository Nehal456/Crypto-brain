from __future__ import annotations

from abc import ABC, abstractmethod

from shared.events.event import DomainEvent


class EventBus(ABC):
    @abstractmethod
    def publish(self, event: DomainEvent) -> None:
        raise NotImplementedError

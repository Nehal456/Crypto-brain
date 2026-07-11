from __future__ import annotations

from dataclasses import dataclass

from shared.events.envelope import EventEnvelope


@dataclass(frozen=True)
class IdempotencyClaim:
    event_id: str
    key: str
    acquired: bool


class RedisIdempotencyGuard:
    """
    Atomic Redis-backed event replay protection.

    A unique event_id may be claimed only once during the
    configured retention window.
    """

    KEY_PREFIX = "crypto:idempotency:event"

    def __init__(
        self,
        client,
        *,
        retention_seconds: int = 604_800,
    ) -> None:
        if retention_seconds < 1:
            raise ValueError(
                "retention_seconds must be at least 1."
            )

        self.client = client
        self.retention_seconds = retention_seconds

    def claim(
        self,
        event: EventEnvelope,
    ) -> IdempotencyClaim:
        key = self.key_for(
            event.event_id
        )

        acquired = self.client.set(
            key,
            event.source,
            nx=True,
            ex=self.retention_seconds,
        )

        return IdempotencyClaim(
            event_id=event.event_id,
            key=key,
            acquired=bool(acquired),
        )

    def is_claimed(
        self,
        event_id: str,
    ) -> bool:
        return bool(
            self.client.exists(
                self.key_for(event_id)
            )
        )

    def release(
        self,
        event_id: str,
    ) -> int:
        return int(
            self.client.delete(
                self.key_for(event_id)
            )
        )

    @classmethod
    def key_for(
        cls,
        event_id: str,
    ) -> str:
        if not isinstance(event_id, str):
            raise TypeError(
                "event_id must be a string."
            )

        if not event_id.strip():
            raise ValueError(
                "event_id must not be empty."
            )

        return (
            f"{cls.KEY_PREFIX}:"
            f"{event_id}"
        )

from datetime import datetime, timezone
from uuid import uuid4

import pytest

from shared.events.envelope import EventEnvelope
from shared.infrastructure.idempotency import (
    RedisIdempotencyGuard,
)


NOW = datetime(
    2026,
    7,
    10,
    10,
    0,
    0,
    tzinfo=timezone.utc,
)


def create_event() -> EventEnvelope:
    return EventEnvelope(
        event_id=str(uuid4()),
        event_type="protection.exit.requested",
        event_version=1,
        source="protection-pipeline",
        correlation_id=str(uuid4()),
        causation_id=None,
        aggregate_id="position-123",
        occurred_at=NOW,
        payload={
            "symbol": "BTC/USDT",
            "price": "129.60",
        },
    )


class FakeRedis:
    def __init__(self) -> None:
        self.values = {}
        self.set_calls = []
        self.delete_calls = []

    def set(
        self,
        key,
        value,
        *,
        nx=False,
        ex=None,
    ):
        self.set_calls.append(
            {
                "key": key,
                "value": value,
                "nx": nx,
                "ex": ex,
            }
        )

        if nx and key in self.values:
            return None

        self.values[key] = value

        return True

    def exists(
        self,
        key,
    ):
        return int(
            key in self.values
        )

    def delete(
        self,
        key,
    ):
        self.delete_calls.append(key)

        if key not in self.values:
            return 0

        del self.values[key]

        return 1


def test_first_event_claim_is_acquired() -> None:
    client = FakeRedis()

    guard = RedisIdempotencyGuard(
        client
    )

    event = create_event()

    claim = guard.claim(event)

    assert claim.acquired is True
    assert claim.event_id == event.event_id

    assert (
        claim.key
        == guard.key_for(event.event_id)
    )


def test_duplicate_event_claim_is_rejected() -> None:
    client = FakeRedis()

    guard = RedisIdempotencyGuard(
        client
    )

    event = create_event()

    first = guard.claim(event)
    second = guard.claim(event)

    assert first.acquired is True
    assert second.acquired is False


def test_different_event_ids_are_independent() -> None:
    client = FakeRedis()

    guard = RedisIdempotencyGuard(
        client
    )

    first_event = create_event()
    second_event = create_event()

    assert (
        guard.claim(first_event).acquired
        is True
    )

    assert (
        guard.claim(second_event).acquired
        is True
    )


def test_claim_uses_atomic_nx_and_expiry() -> None:
    client = FakeRedis()

    guard = RedisIdempotencyGuard(
        client,
        retention_seconds=3600,
    )

    event = create_event()

    guard.claim(event)

    call = client.set_calls[0]

    assert call["nx"] is True
    assert call["ex"] == 3600


def test_claim_stores_event_source() -> None:
    client = FakeRedis()

    guard = RedisIdempotencyGuard(
        client
    )

    event = create_event()

    claim = guard.claim(event)

    assert (
        client.values[claim.key]
        == event.source
    )


def test_is_claimed_returns_false_before_claim() -> None:
    guard = RedisIdempotencyGuard(
        FakeRedis()
    )

    event = create_event()

    assert (
        guard.is_claimed(event.event_id)
        is False
    )


def test_is_claimed_returns_true_after_claim() -> None:
    guard = RedisIdempotencyGuard(
        FakeRedis()
    )

    event = create_event()

    guard.claim(event)

    assert (
        guard.is_claimed(event.event_id)
        is True
    )


def test_release_allows_event_to_be_claimed_again() -> None:
    client = FakeRedis()

    guard = RedisIdempotencyGuard(
        client
    )

    event = create_event()

    assert guard.claim(event).acquired is True

    assert guard.release(event.event_id) == 1

    assert guard.claim(event).acquired is True


def test_release_unknown_event_returns_zero() -> None:
    guard = RedisIdempotencyGuard(
        FakeRedis()
    )

    assert (
        guard.release(str(uuid4()))
        == 0
    )


def test_rejects_invalid_retention_seconds() -> None:
    with pytest.raises(
        ValueError,
        match="retention_seconds",
    ):
        RedisIdempotencyGuard(
            FakeRedis(),
            retention_seconds=0,
        )


def test_key_contains_event_id() -> None:
    event_id = str(uuid4())

    key = RedisIdempotencyGuard.key_for(
        event_id
    )

    assert event_id in key

    assert key.startswith(
        "crypto:idempotency:event:"
    )


def test_key_rejects_empty_event_id() -> None:
    with pytest.raises(
        ValueError,
        match="event_id",
    ):
        RedisIdempotencyGuard.key_for(
            " "
        )


def test_key_rejects_non_string_event_id() -> None:
    with pytest.raises(
        TypeError,
        match="event_id",
    ):
        RedisIdempotencyGuard.key_for(
            123
        )

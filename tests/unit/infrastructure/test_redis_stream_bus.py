from datetime import datetime, timezone
from uuid import uuid4

import pytest
from redis.exceptions import ResponseError

from shared.events.envelope import EventEnvelope
from shared.infrastructure.redis_stream_bus import (
    RedisStreamBus,
    StreamMessage,
)


NOW = datetime(
    2026,
    7,
    9,
    12,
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
        self.xadd_calls = []
        self.xgroup_create_calls = []
        self.xreadgroup_response = []
        self.xack_calls = []
        self.xautoclaim_response = (
            b"0-0",
            [],
            [],
        )
        self.raise_group_error = None

    def xadd(
        self,
        name,
        fields,
        **kwargs,
    ):
        self.xadd_calls.append(
            (
                name,
                fields,
                kwargs,
            )
        )

        return b"1000-1"

    def xgroup_create(
        self,
        **kwargs,
    ):
        self.xgroup_create_calls.append(
            kwargs
        )

        if self.raise_group_error is not None:
            raise self.raise_group_error

        return True

    def xreadgroup(
        self,
        **kwargs,
    ):
        return self.xreadgroup_response

    def xack(
        self,
        *args,
    ):
        self.xack_calls.append(args)
        return 1

    def xautoclaim(
        self,
        **kwargs,
    ):
        return self.xautoclaim_response


def test_publish_serializes_event() -> None:
    client = FakeRedis()
    bus = RedisStreamBus(client)
    event = create_event()

    message_id = bus.publish(
        "crypto.events",
        event,
    )

    assert message_id == "1000-1"

    stream, fields, options = (
        client.xadd_calls[0]
    )

    assert stream == "crypto.events"

    assert (
        EventEnvelope.from_json(
            fields["event"]
        )
        == event
    )

    assert options["maxlen"] == 100_000
    assert options["approximate"] is True


def test_rejects_invalid_max_stream_length() -> None:
    with pytest.raises(
        ValueError,
        match="max_stream_length",
    ):
        RedisStreamBus(
            FakeRedis(),
            max_stream_length=0,
        )


def test_ensure_group_creates_stream() -> None:
    client = FakeRedis()
    bus = RedisStreamBus(client)

    bus.ensure_group(
        "crypto.events",
        "protection-workers",
    )

    call = client.xgroup_create_calls[0]

    assert call["name"] == "crypto.events"
    assert call["groupname"] == "protection-workers"
    assert call["id"] == "0"
    assert call["mkstream"] is True


def test_existing_group_is_idempotent() -> None:
    client = FakeRedis()

    client.raise_group_error = ResponseError(
        "BUSYGROUP Consumer Group name already exists"
    )

    bus = RedisStreamBus(client)

    bus.ensure_group(
        "crypto.events",
        "protection-workers",
    )


def test_unexpected_group_error_is_raised() -> None:
    client = FakeRedis()

    client.raise_group_error = ResponseError(
        "ERR unexpected failure"
    )

    bus = RedisStreamBus(client)

    with pytest.raises(
        ResponseError,
        match="unexpected failure",
    ):
        bus.ensure_group(
            "crypto.events",
            "protection-workers",
        )


def test_read_parses_event_message() -> None:
    client = FakeRedis()
    bus = RedisStreamBus(client)
    event = create_event()

    client.xreadgroup_response = [
        (
            b"crypto.events",
            [
                (
                    b"1000-1",
                    {
                        b"event": (
                            event.to_json().encode()
                        ),
                    },
                ),
            ],
        ),
    ]

    messages = bus.read(
        "crypto.events",
        "protection-workers",
        "worker-1",
    )

    assert len(messages) == 1
    assert messages[0].stream == "crypto.events"
    assert messages[0].message_id == "1000-1"
    assert messages[0].event == event


def test_read_returns_empty_list() -> None:
    bus = RedisStreamBus(
        FakeRedis()
    )

    assert (
        bus.read(
            "crypto.events",
            "protection-workers",
            "worker-1",
        )
        == []
    )


def test_read_rejects_invalid_count() -> None:
    bus = RedisStreamBus(
        FakeRedis()
    )

    with pytest.raises(
        ValueError,
        match="count",
    ):
        bus.read(
            "crypto.events",
            "protection-workers",
            "worker-1",
            count=0,
        )


def test_read_rejects_negative_block_time() -> None:
    bus = RedisStreamBus(
        FakeRedis()
    )

    with pytest.raises(
        ValueError,
        match="block_ms",
    ):
        bus.read(
            "crypto.events",
            "protection-workers",
            "worker-1",
            block_ms=-1,
        )


def test_acknowledge_calls_xack() -> None:
    client = FakeRedis()
    bus = RedisStreamBus(client)

    result = bus.acknowledge(
        "crypto.events",
        "protection-workers",
        "1000-1",
    )

    assert result == 1

    assert client.xack_calls == [
        (
            "crypto.events",
            "protection-workers",
            "1000-1",
        )
    ]


def test_recover_stale_parses_claimed_event() -> None:
    client = FakeRedis()
    bus = RedisStreamBus(client)
    event = create_event()

    client.xautoclaim_response = (
        b"0-0",
        [
            (
                b"1000-1",
                {
                    b"event": (
                        event.to_json().encode()
                    ),
                },
            ),
        ],
        [],
    )

    next_id, messages = bus.recover_stale(
        "crypto.events",
        "protection-workers",
        "recovery-worker",
        min_idle_ms=30_000,
    )

    assert next_id == "0-0"
    assert len(messages) == 1
    assert messages[0].event == event


def test_recover_stale_rejects_negative_idle() -> None:
    bus = RedisStreamBus(
        FakeRedis()
    )

    with pytest.raises(
        ValueError,
        match="min_idle_ms",
    ):
        bus.recover_stale(
            "crypto.events",
            "protection-workers",
            "worker-1",
            min_idle_ms=-1,
        )


def test_dead_letter_preserves_original_event() -> None:
    client = FakeRedis()
    bus = RedisStreamBus(client)
    event = create_event()

    message = StreamMessage(
        stream="crypto.events",
        message_id="1000-1",
        event=event,
    )

    dlq_id = bus.dead_letter(
        "crypto.events",
        "protection-workers",
        message,
        reason="Invalid domain transition",
    )

    assert dlq_id == "1000-1"

    stream, fields, _ = (
        client.xadd_calls[-1]
    )

    assert stream == "crypto.events.dlq"

    assert (
        EventEnvelope.from_json(
            fields["event"]
        )
        == event
    )

    assert (
        fields["original_message_id"]
        == "1000-1"
    )

    assert (
        fields["failure_reason"]
        == "Invalid domain transition"
    )

    assert len(client.xack_calls) == 1


def test_dead_letter_rejects_empty_reason() -> None:
    client = FakeRedis()
    bus = RedisStreamBus(client)
    event = create_event()

    message = StreamMessage(
        stream="crypto.events",
        message_id="1000-1",
        event=event,
    )

    with pytest.raises(
        ValueError,
        match="reason",
    ):
        bus.dead_letter(
            "crypto.events",
            "protection-workers",
            message,
            reason=" ",
        )


def test_missing_event_field_is_rejected() -> None:
    client = FakeRedis()
    bus = RedisStreamBus(client)

    client.xreadgroup_response = [
        (
            b"crypto.events",
            [
                (
                    b"1000-1",
                    {
                        b"wrong": b"value",
                    },
                ),
            ],
        ),
    ]

    with pytest.raises(
        ValueError,
        match="missing the event field",
    ):
        bus.read(
            "crypto.events",
            "protection-workers",
            "worker-1",
        )

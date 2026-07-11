from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

import pytest

from shared.events.envelope import EventEnvelope


NOW = datetime(
    2026,
    7,
    9,
    10,
    0,
    0,
    tzinfo=timezone.utc,
)


def create_event(
    **overrides,
) -> EventEnvelope:
    values = {
        "event_id": str(uuid4()),
        "event_type": "protection.exit.requested",
        "event_version": 1,
        "source": "protection-pipeline",
        "correlation_id": str(uuid4()),
        "causation_id": None,
        "aggregate_id": "position-123",
        "occurred_at": NOW,
        "payload": {
            "symbol": "BTC/USDT",
            "price": "129.60",
        },
    }

    values.update(overrides)

    return EventEnvelope(**values)


def test_valid_event_is_created() -> None:
    event = create_event()

    assert (
        event.event_type
        == "protection.exit.requested"
    )

    assert event.event_version == 1


def test_event_round_trip_preserves_contract() -> None:
    event = create_event()

    restored = EventEnvelope.from_json(
        event.to_json()
    )

    assert restored == event


def test_event_serialization_is_deterministic() -> None:
    event = create_event()

    assert event.to_json() == event.to_json()


def test_rejects_invalid_event_id() -> None:
    with pytest.raises(
        ValueError,
        match="event_id",
    ):
        create_event(
            event_id="not-a-uuid"
        )


def test_rejects_invalid_correlation_id() -> None:
    with pytest.raises(
        ValueError,
        match="correlation_id",
    ):
        create_event(
            correlation_id="bad-id"
        )


def test_rejects_invalid_causation_id() -> None:
    with pytest.raises(
        ValueError,
        match="causation_id",
    ):
        create_event(
            causation_id="bad-id"
        )


def test_rejects_empty_event_type() -> None:
    with pytest.raises(
        ValueError,
        match="event_type",
    ):
        create_event(
            event_type=" "
        )


def test_rejects_zero_event_version() -> None:
    with pytest.raises(
        ValueError,
        match="event_version",
    ):
        create_event(
            event_version=0
        )


def test_rejects_empty_source() -> None:
    with pytest.raises(
        ValueError,
        match="source",
    ):
        create_event(
            source=""
        )


def test_rejects_naive_datetime() -> None:
    with pytest.raises(
        ValueError,
        match="timezone-aware",
    ):
        create_event(
            occurred_at=datetime(
                2026,
                7,
                9,
                10,
                0,
                0,
            )
        )


def test_rejects_non_dictionary_payload() -> None:
    with pytest.raises(
        TypeError,
        match="dictionary",
    ):
        create_event(
            payload=["BTC/USDT"]
        )


def test_rejects_non_json_serializable_payload() -> None:
    with pytest.raises(
        ValueError,
        match="JSON serializable",
    ):
        create_event(
            payload={
                "price": Decimal("129.60"),
            }
        )


def test_rejects_invalid_json() -> None:
    with pytest.raises(
        ValueError,
        match="invalid JSON",
    ):
        EventEnvelope.from_json(
            "{broken-json"
        )


def test_rejects_missing_contract_fields() -> None:
    with pytest.raises(
        ValueError,
        match="missing fields",
    ):
        EventEnvelope.from_json(
            '{"event_id":"missing-everything"}'
        )

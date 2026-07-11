from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from uuid import UUID


@dataclass(frozen=True)
class EventEnvelope:
    """
    Immutable cross-service event contract.

    Domain objects remain internal to services.
    EventEnvelope is the serialized boundary between services.
    """

    event_id: str
    event_type: str
    event_version: int
    source: str
    correlation_id: str
    causation_id: str | None
    aggregate_id: str
    occurred_at: datetime
    payload: dict[str, Any]

    def __post_init__(self) -> None:
        self._validate_identifier(
            self.event_id,
            "event_id",
        )

        self._validate_identifier(
            self.correlation_id,
            "correlation_id",
        )

        if self.causation_id is not None:
            self._validate_identifier(
                self.causation_id,
                "causation_id",
            )

        if not self.event_type.strip():
            raise ValueError(
                "event_type must not be empty."
            )

        if self.event_version < 1:
            raise ValueError(
                "event_version must be at least 1."
            )

        if not self.source.strip():
            raise ValueError(
                "source must not be empty."
            )

        if not self.aggregate_id.strip():
            raise ValueError(
                "aggregate_id must not be empty."
            )

        if self.occurred_at.tzinfo is None:
            raise ValueError(
                "occurred_at must be timezone-aware."
            )

        if not isinstance(self.payload, dict):
            raise TypeError(
                "payload must be a dictionary."
            )

        try:
            json.dumps(self.payload)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "payload must be JSON serializable."
            ) from exc

    def to_json(self) -> str:
        data = {
            "event_id": self.event_id,
            "event_type": self.event_type,
            "event_version": self.event_version,
            "source": self.source,
            "correlation_id": self.correlation_id,
            "causation_id": self.causation_id,
            "aggregate_id": self.aggregate_id,
            "occurred_at": (
                self.occurred_at
                .astimezone(timezone.utc)
                .isoformat()
            ),
            "payload": self.payload,
        }

        return json.dumps(
            data,
            separators=(",", ":"),
            sort_keys=True,
        )

    @classmethod
    def from_json(
        cls,
        raw: str,
    ) -> EventEnvelope:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Event envelope contains invalid JSON."
            ) from exc

        if not isinstance(data, dict):
            raise ValueError(
                "Event envelope must be a JSON object."
            )

        required_fields = {
            "event_id",
            "event_type",
            "event_version",
            "source",
            "correlation_id",
            "causation_id",
            "aggregate_id",
            "occurred_at",
            "payload",
        }

        missing = required_fields - data.keys()

        if missing:
            raise ValueError(
                "Event envelope is missing fields: "
                + ", ".join(sorted(missing))
            )

        try:
            occurred_at = datetime.fromisoformat(
                data["occurred_at"]
            )
        except (
            TypeError,
            ValueError,
        ) as exc:
            raise ValueError(
                "occurred_at must be a valid ISO datetime."
            ) from exc

        return cls(
            event_id=data["event_id"],
            event_type=data["event_type"],
            event_version=data["event_version"],
            source=data["source"],
            correlation_id=data["correlation_id"],
            causation_id=data["causation_id"],
            aggregate_id=data["aggregate_id"],
            occurred_at=occurred_at,
            payload=data["payload"],
        )

    @staticmethod
    def _validate_identifier(
        value: str,
        field_name: str,
    ) -> None:
        try:
            UUID(value)
        except (
            TypeError,
            ValueError,
            AttributeError,
        ) as exc:
            raise ValueError(
                f"{field_name} must be a valid UUID."
            ) from exc

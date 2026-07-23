from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class DomainEvent:
    """
    Base event published throughout Crypto Brain.
    """

    event_id: str
    correlation_id: str
    event_type: str
    source: str
    occurred_at: datetime = field(
        default_factory=lambda: datetime.now(UTC)
    )
    payload: dict[str, Any] = field(default_factory=dict)

from __future__ import annotations

from dataclasses import dataclass

from redis.exceptions import ResponseError

from shared.events.envelope import EventEnvelope


@dataclass(frozen=True)
class StreamMessage:
    stream: str
    message_id: str
    event: EventEnvelope


class RedisStreamBus:
    """
    Redis Streams transport for Crypto Brain events.

    Responsibilities:
    - publish immutable EventEnvelope objects
    - create consumer groups safely
    - read new events through consumer groups
    - acknowledge successfully processed events
    - recover stale pending deliveries
    - move failed events to a dead-letter stream
    """

    EVENT_FIELD = "event"

    def __init__(
        self,
        client,
        *,
        max_stream_length: int = 100_000,
    ) -> None:
        if max_stream_length < 1:
            raise ValueError(
                "max_stream_length must be at least 1."
            )

        self.client = client
        self.max_stream_length = max_stream_length

    def publish(
        self,
        stream: str,
        event: EventEnvelope,
    ) -> str:
        self._validate_name(
            stream,
            "stream",
        )

        message_id = self.client.xadd(
            stream,
            {
                self.EVENT_FIELD: event.to_json(),
            },
            maxlen=self.max_stream_length,
            approximate=True,
        )

        return self._decode(message_id)

    def ensure_group(
        self,
        stream: str,
        group: str,
        *,
        start_id: str = "0",
    ) -> None:
        self._validate_name(
            stream,
            "stream",
        )

        self._validate_name(
            group,
            "group",
        )

        try:
            self.client.xgroup_create(
                name=stream,
                groupname=group,
                id=start_id,
                mkstream=True,
            )
        except ResponseError as exc:
            if "BUSYGROUP" not in str(exc):
                raise

    def read(
        self,
        stream: str,
        group: str,
        consumer: str,
        *,
        count: int = 10,
        block_ms: int = 1000,
    ) -> list[StreamMessage]:
        self._validate_read_options(
            count=count,
            block_ms=block_ms,
        )

        response = self.client.xreadgroup(
            groupname=group,
            consumername=consumer,
            streams={
                stream: ">",
            },
            count=count,
            block=block_ms,
        )

        return self._parse_response(
            response
        )

    def acknowledge(
        self,
        stream: str,
        group: str,
        message_id: str,
    ) -> int:
        return int(
            self.client.xack(
                stream,
                group,
                message_id,
            )
        )

    def recover_stale(
        self,
        stream: str,
        group: str,
        consumer: str,
        *,
        min_idle_ms: int,
        count: int = 10,
        start_id: str = "0-0",
    ) -> tuple[
        str,
        list[StreamMessage],
    ]:
        if min_idle_ms < 0:
            raise ValueError(
                "min_idle_ms must not be negative."
            )

        if count < 1:
            raise ValueError(
                "count must be at least 1."
            )

        response = self.client.xautoclaim(
            name=stream,
            groupname=group,
            consumername=consumer,
            min_idle_time=min_idle_ms,
            start_id=start_id,
            count=count,
        )

        next_start_id = self._decode(
            response[0]
        )

        claimed_entries = response[1]

        parsed = self._parse_response(
            [
                (
                    stream,
                    claimed_entries,
                )
            ]
        )

        return (
            next_start_id,
            parsed,
        )

    def dead_letter(
        self,
        source_stream: str,
        group: str,
        message: StreamMessage,
        *,
        reason: str,
    ) -> str:
        if not reason.strip():
            raise ValueError(
                "Dead-letter reason must not be empty."
            )

        dead_letter_stream = (
            f"{source_stream}.dlq"
        )

        dlq_id = self.client.xadd(
            dead_letter_stream,
            {
                "event": message.event.to_json(),
                "original_stream": source_stream,
                "original_message_id": (
                    message.message_id
                ),
                "consumer_group": group,
                "failure_reason": reason,
            },
            maxlen=self.max_stream_length,
            approximate=True,
        )

        self.acknowledge(
            source_stream,
            group,
            message.message_id,
        )

        return self._decode(dlq_id)

    def _parse_response(
        self,
        response,
    ) -> list[StreamMessage]:
        messages: list[StreamMessage] = []

        if not response:
            return messages

        for raw_stream, entries in response:
            stream = self._decode(
                raw_stream
            )

            for raw_id, fields in entries:
                message_id = self._decode(
                    raw_id
                )

                normalized_fields = {
                    self._decode(key): self._decode(value)
                    for key, value in fields.items()
                }

                if (
                    self.EVENT_FIELD
                    not in normalized_fields
                ):
                    raise ValueError(
                        "Stream message is missing "
                        "the event field."
                    )

                event = EventEnvelope.from_json(
                    normalized_fields[
                        self.EVENT_FIELD
                    ]
                )

                messages.append(
                    StreamMessage(
                        stream=stream,
                        message_id=message_id,
                        event=event,
                    )
                )

        return messages

    @staticmethod
    def _decode(value) -> str:
        if isinstance(value, bytes):
            return value.decode("utf-8")

        return str(value)

    @staticmethod
    def _validate_name(
        value: str,
        field_name: str,
    ) -> None:
        if not isinstance(value, str):
            raise TypeError(
                f"{field_name} must be a string."
            )

        if not value.strip():
            raise ValueError(
                f"{field_name} must not be empty."
            )

    @staticmethod
    def _validate_read_options(
        *,
        count: int,
        block_ms: int,
    ) -> None:
        if count < 1:
            raise ValueError(
                "count must be at least 1."
            )

        if block_ms < 0:
            raise ValueError(
                "block_ms must not be negative."
            )

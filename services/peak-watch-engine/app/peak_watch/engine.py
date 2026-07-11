from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from shared.domain.enums import (
    ExitReason,
    PositionState,
    ProtectionState,
    SignalPriority,
)
from shared.domain.market import PriceTick
from shared.domain.position import Position
from shared.domain.signals import ExitSignal


@dataclass(frozen=True, slots=True)
class ReversalEvidence:
    drawdown_percent: Decimal
    consecutive_lower_moves: int
    downward_velocity_per_second: Decimal
    downward_acceleration_per_second: Decimal
    reversal_score: Decimal


class PeakWatchEngine:
    """Detect time-aware price reversal evidence per position."""

    REVERSAL_EXIT_THRESHOLD = Decimal("0.80")

    DRAWDOWN_WEIGHT = Decimal("0.30")
    LOWER_MOVES_WEIGHT = Decimal("0.20")
    VELOCITY_WEIGHT = Decimal("0.35")
    ACCELERATION_WEIGHT = Decimal("0.15")

    DRAWDOWN_FULL_SCORE_AT = Decimal("0.50")
    LOWER_MOVES_FULL_SCORE_AT = 4
    VELOCITY_FULL_SCORE_AT = Decimal("0.20")
    ACCELERATION_FULL_SCORE_AT = Decimal("0.10")

    def __init__(
        self,
        history_size: int = 20,
    ) -> None:
        if history_size < 3:
            raise ValueError(
                "Peak Watch history size must be at least 3."
            )

        self._history_size = history_size

        self._tick_histories: dict[
            str,
            deque[PriceTick],
        ] = {}

    def process_tick(
        self,
        position: Position,
        tick: PriceTick,
        allow_intelligent_exit: bool = True,
    ) -> ExitSignal | None:
        if position.state is not PositionState.OPEN:
            return None

        if tick.symbol != position.symbol:
            raise ValueError(
                "Price tick symbol does not match position symbol."
            )

        tick_history = self._get_tick_history(
            position.position_id
        )

        self._validate_tick_order(
            tick_history,
            tick,
        )

        position.update_price(tick.price)
        tick_history.append(tick)

        if tick.price <= position.hard_trailing_exit_price:
            position.protection_state = ProtectionState.HARD_EXIT

            return self._create_exit_signal(
                position=position,
                reason=ExitReason.HARD_TRAILING_STOP,
                priority=SignalPriority.CRITICAL,
                confidence=Decimal("1"),
                timestamp=tick.timestamp,
            )

        if (
            position.protection_state
            is not ProtectionState.PEAK_WATCH
        ):
            return None

        evidence = self.calculate_reversal_evidence(
            position
        )

        if (
            evidence.reversal_score
            < self.REVERSAL_EXIT_THRESHOLD
        ):
            return None

        if not allow_intelligent_exit:
            return None

        position.protection_state = (
            ProtectionState.REVERSAL_CONFIRM
        )

        return self._create_exit_signal(
            position=position,
            reason=ExitReason.INTELLIGENT_PEAK_REVERSAL,
            priority=SignalPriority.HIGH,
            confidence=evidence.reversal_score,
            timestamp=tick.timestamp,
        )

    def calculate_reversal_evidence(
        self,
        position: Position,
    ) -> ReversalEvidence:
        ticks = self._get_tick_history(
            position.position_id
        )

        drawdown_percent = position.peak_drawdown_percent

        consecutive_lower_moves = (
            self._count_consecutive_lower_moves(
                ticks
            )
        )

        velocity = (
            self._calculate_downward_velocity_per_second(
                ticks
            )
        )

        acceleration = (
            self._calculate_downward_acceleration_per_second(
                ticks
            )
        )

        drawdown_score = self._normalize(
            drawdown_percent,
            self.DRAWDOWN_FULL_SCORE_AT,
        )

        lower_moves_score = self._normalize(
            Decimal(consecutive_lower_moves),
            Decimal(self.LOWER_MOVES_FULL_SCORE_AT),
        )

        velocity_score = self._normalize(
            velocity,
            self.VELOCITY_FULL_SCORE_AT,
        )

        acceleration_score = self._normalize(
            acceleration,
            self.ACCELERATION_FULL_SCORE_AT,
        )

        reversal_score = (
            drawdown_score * self.DRAWDOWN_WEIGHT
            + lower_moves_score * self.LOWER_MOVES_WEIGHT
            + velocity_score * self.VELOCITY_WEIGHT
            + acceleration_score * self.ACCELERATION_WEIGHT
        )

        return ReversalEvidence(
            drawdown_percent=drawdown_percent,
            consecutive_lower_moves=consecutive_lower_moves,
            downward_velocity_per_second=velocity,
            downward_acceleration_per_second=acceleration,
            reversal_score=reversal_score,
        )

    def remove_position_history(
        self,
        position_id: str,
    ) -> None:
        self._tick_histories.pop(
            position_id,
            None,
        )

    def _get_tick_history(
        self,
        position_id: str,
    ) -> deque[PriceTick]:
        if position_id not in self._tick_histories:
            self._tick_histories[position_id] = deque(
                maxlen=self._history_size
            )

        return self._tick_histories[position_id]

    @staticmethod
    def _validate_tick_order(
        ticks: deque[PriceTick],
        tick: PriceTick,
    ) -> None:
        if not ticks:
            return

        if tick.timestamp <= ticks[-1].timestamp:
            raise ValueError(
                "Price ticks must arrive in strictly increasing "
                "timestamp order."
            )

    @staticmethod
    def _count_consecutive_lower_moves(
        ticks: deque[PriceTick],
    ) -> int:
        tick_list = list(ticks)

        if len(tick_list) < 2:
            return 0

        count = 0

        for index in range(
            len(tick_list) - 1,
            0,
            -1,
        ):
            if (
                tick_list[index].price
                < tick_list[index - 1].price
            ):
                count += 1
                continue

            break

        return count

    @staticmethod
    def _drop_rate_per_second(
        first: PriceTick,
        second: PriceTick,
    ) -> Decimal:
        if second.price >= first.price:
            return Decimal("0")

        elapsed_seconds = Decimal(
            str(
                (
                    second.timestamp
                    - first.timestamp
                ).total_seconds()
            )
        )

        if elapsed_seconds <= Decimal("0"):
            return Decimal("0")

        drop_percent = (
            (first.price - second.price)
            / first.price
            * Decimal("100")
        )

        return drop_percent / elapsed_seconds

    def _calculate_downward_velocity_per_second(
        self,
        ticks: deque[PriceTick],
    ) -> Decimal:
        tick_list = list(ticks)

        if len(tick_list) < 2:
            return Decimal("0")

        return self._drop_rate_per_second(
            tick_list[-2],
            tick_list[-1],
        )

    def _calculate_downward_acceleration_per_second(
        self,
        ticks: deque[PriceTick],
    ) -> Decimal:
        tick_list = list(ticks)

        if len(tick_list) < 3:
            return Decimal("0")

        first_rate = self._drop_rate_per_second(
            tick_list[-3],
            tick_list[-2],
        )

        second_rate = self._drop_rate_per_second(
            tick_list[-2],
            tick_list[-1],
        )

        if second_rate <= first_rate:
            return Decimal("0")

        return second_rate - first_rate

    @staticmethod
    def _normalize(
        value: Decimal,
        full_score_at: Decimal,
    ) -> Decimal:
        if value <= Decimal("0"):
            return Decimal("0")

        return min(
            value / full_score_at,
            Decimal("1"),
        )

    @staticmethod
    def _create_exit_signal(
        position: Position,
        reason: ExitReason,
        priority: SignalPriority,
        confidence: Decimal,
        timestamp: datetime,
    ) -> ExitSignal:
        position.state = PositionState.EXIT_SIGNALLED

        return ExitSignal(
            signal_id=str(uuid4()),
            position_id=position.position_id,
            symbol=position.symbol,
            reason=reason,
            trigger_price=position.current_price,
            priority=priority,
            confidence=confidence,
            timestamp=timestamp,
        )

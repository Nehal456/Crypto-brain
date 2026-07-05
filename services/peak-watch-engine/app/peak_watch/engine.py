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
from shared.domain.position import Position
from shared.domain.signals import ExitSignal


@dataclass(frozen=True, slots=True)
class ReversalEvidence:
    drawdown_percent: Decimal
    consecutive_lower_moves: int
    downward_velocity: Decimal
    downward_acceleration: Decimal
    reversal_score: Decimal


class PeakWatchEngine:
    """Track independent position peaks and price reversal evidence."""

    REVERSAL_EXIT_THRESHOLD = Decimal("0.80")

    DRAWDOWN_WEIGHT = Decimal("0.35")
    LOWER_MOVES_WEIGHT = Decimal("0.25")
    VELOCITY_WEIGHT = Decimal("0.25")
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

        self._price_histories: dict[
            str,
            deque[Decimal],
        ] = {}

    def process_price(
        self,
        position: Position,
        price: Decimal,
    ) -> ExitSignal | None:
        if position.state is not PositionState.OPEN:
            return None

        position.update_price(price)

        price_history = self._get_price_history(
            position.position_id
        )

        price_history.append(price)

        if price <= position.hard_trailing_exit_price:
            position.protection_state = ProtectionState.HARD_EXIT

            return self._create_exit_signal(
                position=position,
                reason=ExitReason.HARD_TRAILING_STOP,
                priority=SignalPriority.CRITICAL,
                confidence=Decimal("1"),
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

        position.protection_state = (
            ProtectionState.REVERSAL_CONFIRM
        )

        return self._create_exit_signal(
            position=position,
            reason=ExitReason.INTELLIGENT_PEAK_REVERSAL,
            priority=SignalPriority.HIGH,
            confidence=evidence.reversal_score,
        )

    def calculate_reversal_evidence(
        self,
        position: Position,
    ) -> ReversalEvidence:
        price_history = self._get_price_history(
            position.position_id
        )

        drawdown_percent = position.peak_drawdown_percent

        consecutive_lower_moves = (
            self._count_consecutive_lower_moves(
                price_history
            )
        )

        downward_velocity = (
            self._calculate_downward_velocity(
                price_history
            )
        )

        downward_acceleration = (
            self._calculate_downward_acceleration(
                price_history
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
            downward_velocity,
            self.VELOCITY_FULL_SCORE_AT,
        )

        acceleration_score = self._normalize(
            downward_acceleration,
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
            downward_velocity=downward_velocity,
            downward_acceleration=downward_acceleration,
            reversal_score=reversal_score,
        )

    def remove_position_history(
        self,
        position_id: str,
    ) -> None:
        self._price_histories.pop(
            position_id,
            None,
        )

    def _get_price_history(
        self,
        position_id: str,
    ) -> deque[Decimal]:
        if position_id not in self._price_histories:
            self._price_histories[position_id] = deque(
                maxlen=self._history_size
            )

        return self._price_histories[position_id]

    @staticmethod
    def _count_consecutive_lower_moves(
        prices: deque[Decimal],
    ) -> int:
        price_list = list(prices)

        if len(price_list) < 2:
            return 0

        count = 0

        for index in range(
            len(price_list) - 1,
            0,
            -1,
        ):
            if (
                price_list[index]
                < price_list[index - 1]
            ):
                count += 1
                continue

            break

        return count

    @staticmethod
    def _calculate_downward_velocity(
        prices: deque[Decimal],
    ) -> Decimal:
        price_list = list(prices)

        if len(price_list) < 2:
            return Decimal("0")

        previous_price = price_list[-2]
        current_price = price_list[-1]

        if current_price >= previous_price:
            return Decimal("0")

        return (
            (previous_price - current_price)
            / previous_price
            * Decimal("100")
        )

    def _calculate_downward_acceleration(
        self,
        prices: deque[Decimal],
    ) -> Decimal:
        price_list = list(prices)

        if len(price_list) < 3:
            return Decimal("0")

        first = price_list[-3]
        second = price_list[-2]
        third = price_list[-1]

        first_drop = self._downward_move_percent(
            first,
            second,
        )

        second_drop = self._downward_move_percent(
            second,
            third,
        )

        if second_drop <= first_drop:
            return Decimal("0")

        return second_drop - first_drop

    @staticmethod
    def _downward_move_percent(
        previous_price: Decimal,
        current_price: Decimal,
    ) -> Decimal:
        if current_price >= previous_price:
            return Decimal("0")

        return (
            (previous_price - current_price)
            / previous_price
            * Decimal("100")
        )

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
            timestamp=datetime.now(timezone.utc),
        )

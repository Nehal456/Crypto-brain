from decimal import Decimal

from shared.domain.enums import (
    PositionState,
    ProtectionState,
)
from shared.domain.position import Position
from shared.domain.protection import (
    ProtectionAssessment,
    ProtectionDecision,
)


class ProtectionFusionEngine:
    """Fuse price reversal and microstructure danger evidence."""

    PEAK_WATCH_WEIGHT = Decimal("0.55")
    MICROSTRUCTURE_WEIGHT = Decimal("0.45")

    WATCH_THRESHOLD = Decimal("0.20")
    ELEVATED_DANGER_THRESHOLD = Decimal("0.50")
    INTELLIGENT_EXIT_THRESHOLD = Decimal("0.80")

    MICROSTRUCTURE_OVERRIDE_THRESHOLD = Decimal("0.90")
    PEAK_CONFIRMATION_FOR_OVERRIDE = Decimal("0.20")

    def assess(
        self,
        position: Position,
        peak_watch_score: Decimal,
        microstructure_score: Decimal,
    ) -> ProtectionAssessment:
        self._validate_score(
            "peak_watch_score",
            peak_watch_score,
        )

        self._validate_score(
            "microstructure_score",
            microstructure_score,
        )

        if position.state is not PositionState.OPEN:
            return self._assessment(
                position=position,
                decision=ProtectionDecision.WATCH,
                peak_watch_score=peak_watch_score,
                microstructure_score=microstructure_score,
                fused_danger_score=Decimal("0"),
                reason=(
                    "Position is not open; no new protection "
                    "decision may initiate."
                ),
            )

        if (
            position.current_price
            <= position.hard_trailing_exit_price
        ):
            position.protection_state = ProtectionState.HARD_EXIT

            return self._assessment(
                position=position,
                decision=ProtectionDecision.HARD_EXIT,
                peak_watch_score=peak_watch_score,
                microstructure_score=microstructure_score,
                fused_danger_score=Decimal("1"),
                reason=(
                    "Constitutional hard trailing exit reached."
                ),
            )

        fused_score = (
            peak_watch_score * self.PEAK_WATCH_WEIGHT
            + microstructure_score
            * self.MICROSTRUCTURE_WEIGHT
        )

        if (
            microstructure_score
            >= self.MICROSTRUCTURE_OVERRIDE_THRESHOLD
            and peak_watch_score
            >= self.PEAK_CONFIRMATION_FOR_OVERRIDE
        ):
            position.protection_state = (
                ProtectionState.REVERSAL_CONFIRM
            )

            return self._assessment(
                position=position,
                decision=ProtectionDecision.INTELLIGENT_EXIT,
                peak_watch_score=peak_watch_score,
                microstructure_score=microstructure_score,
                fused_danger_score=fused_score,
                reason=(
                    "Extreme market-structure danger confirmed "
                    "by price reversal evidence."
                ),
            )

        if fused_score >= self.INTELLIGENT_EXIT_THRESHOLD:
            position.protection_state = (
                ProtectionState.REVERSAL_CONFIRM
            )

            return self._assessment(
                position=position,
                decision=ProtectionDecision.INTELLIGENT_EXIT,
                peak_watch_score=peak_watch_score,
                microstructure_score=microstructure_score,
                fused_danger_score=fused_score,
                reason=(
                    "Combined price and market-structure "
                    "evidence confirms intelligent exit."
                ),
            )

        if fused_score >= self.ELEVATED_DANGER_THRESHOLD:
            position.protection_state = (
                ProtectionState.PEAK_WATCH
            )

            return self._assessment(
                position=position,
                decision=ProtectionDecision.ELEVATED_DANGER,
                peak_watch_score=peak_watch_score,
                microstructure_score=microstructure_score,
                fused_danger_score=fused_score,
                reason=(
                    "Combined evidence shows elevated danger "
                    "but does not yet confirm exit."
                ),
            )

        if (
            fused_score >= self.WATCH_THRESHOLD
            or position.protection_state
            is ProtectionState.PEAK_WATCH
        ):
            return self._assessment(
                position=position,
                decision=ProtectionDecision.WATCH,
                peak_watch_score=peak_watch_score,
                microstructure_score=microstructure_score,
                fused_danger_score=fused_score,
                reason=(
                    "Market requires observation; exit evidence "
                    "is not strong enough."
                ),
            )

        return self._assessment(
            position=position,
            decision=ProtectionDecision.RUN,
            peak_watch_score=peak_watch_score,
            microstructure_score=microstructure_score,
            fused_danger_score=fused_score,
            reason=(
                "Protection evidence is low; allow winner to run."
            ),
        )

    @staticmethod
    def _validate_score(
        name: str,
        score: Decimal,
    ) -> None:
        if not (
            Decimal("0")
            <= score
            <= Decimal("1")
        ):
            raise ValueError(
                f"{name} must be between 0 and 1."
            )

    @staticmethod
    def _assessment(
        *,
        position: Position,
        decision: ProtectionDecision,
        peak_watch_score: Decimal,
        microstructure_score: Decimal,
        fused_danger_score: Decimal,
        reason: str,
    ) -> ProtectionAssessment:
        return ProtectionAssessment(
            position_id=position.position_id,
            symbol=position.symbol,
            decision=decision,
            peak_watch_score=peak_watch_score,
            microstructure_score=microstructure_score,
            fused_danger_score=fused_danger_score,
            reason=reason,
        )

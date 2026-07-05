from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum


class ProtectionDecision(StrEnum):
    RUN = "RUN"
    WATCH = "WATCH"
    ELEVATED_DANGER = "ELEVATED_DANGER"
    INTELLIGENT_EXIT = "INTELLIGENT_EXIT"
    HARD_EXIT = "HARD_EXIT"


@dataclass(frozen=True, slots=True)
class ProtectionAssessment:
    position_id: str
    symbol: str
    decision: ProtectionDecision
    peak_watch_score: Decimal
    microstructure_score: Decimal
    fused_danger_score: Decimal
    reason: str

    def __post_init__(self) -> None:
        if not self.position_id.strip():
            raise ValueError(
                "Position ID cannot be empty."
            )

        if not self.symbol.strip():
            raise ValueError(
                "Protection symbol cannot be empty."
            )

        for name, score in (
            ("peak_watch_score", self.peak_watch_score),
            ("microstructure_score", self.microstructure_score),
            ("fused_danger_score", self.fused_danger_score),
        ):
            if not (
                Decimal("0")
                <= score
                <= Decimal("1")
            ):
                raise ValueError(
                    f"{name} must be between 0 and 1."
                )

        if not self.reason.strip():
            raise ValueError(
                "Protection reason cannot be empty."
            )

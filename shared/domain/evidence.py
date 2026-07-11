from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class EvidenceSource:
    name: str
    score: Decimal
    confidence: Decimal
    weight: Decimal

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError(
                "Evidence source name must not be empty."
            )

        for field_name, value in (
            ("score", self.score),
            ("confidence", self.confidence),
            ("weight", self.weight),
        ):
            if value < Decimal("0") or value > Decimal("1"):
                raise ValueError(
                    f"{field_name} must be between 0 and 1."
                )


@dataclass(frozen=True)
class EvidenceBundle:
    sources: tuple[EvidenceSource, ...]

    def total_weight(self) -> Decimal:
        return sum(
            (
                source.weight
                for source in self.sources
            ),
            Decimal("0"),
        )

    def weighted_score(self) -> Decimal:
        total = self.total_weight()

        if total == 0:
            return Decimal("0")

        weighted_sum = sum(
            (
                source.score * source.weight
                for source in self.sources
            ),
            Decimal("0"),
        )

        return weighted_sum / total

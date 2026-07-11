from __future__ import annotations

from decimal import Decimal

from shared.domain.evidence import (
    EvidenceBundle,
    EvidenceSource,
)


class EvidenceFusionEngine:
    """
    Combines intelligence evidence into a normalized bundle.

    This engine DOES NOT make exit decisions.
    It only validates and packages evidence from multiple
    intelligence engines.
    """

    DEFAULT_PEAK_WEIGHT = Decimal("0.45")
    DEFAULT_MICROSTRUCTURE_WEIGHT = Decimal("0.35")
    DEFAULT_REGIME_WEIGHT = Decimal("0.20")

    def combine(
        self,
        *,
        peak_watch_score: Decimal,
        microstructure_score: Decimal,
        market_regime_confidence: Decimal,
        regime_weight: Decimal | None = None,
    ) -> EvidenceBundle:

        if regime_weight is None:
            regime_weight = self.DEFAULT_REGIME_WEIGHT

        self._validate_score(
            peak_watch_score,
            "peak_watch_score",
        )

        self._validate_score(
            microstructure_score,
            "microstructure_score",
        )

        self._validate_score(
            market_regime_confidence,
            "market_regime_confidence",
        )

        self._validate_score(
            regime_weight,
            "regime_weight",
        )

        sources = (
            EvidenceSource(
                name="peak_watch",
                score=peak_watch_score,
                confidence=peak_watch_score,
                weight=self.DEFAULT_PEAK_WEIGHT,
            ),
            EvidenceSource(
                name="microstructure",
                score=microstructure_score,
                confidence=microstructure_score,
                weight=self.DEFAULT_MICROSTRUCTURE_WEIGHT,
            ),
            EvidenceSource(
                name="market_regime",
                score=market_regime_confidence,
                confidence=market_regime_confidence,
                weight=regime_weight,
            ),
        )

        return EvidenceBundle(
            sources=sources,
        )

    @staticmethod
    def _validate_score(
        value: Decimal,
        field_name: str,
    ) -> None:
        if value < Decimal("0") or value > Decimal("1"):
            raise ValueError(
                f"{field_name} must be between 0 and 1."
            )

            
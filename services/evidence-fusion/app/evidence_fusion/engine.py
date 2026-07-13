from __future__ import annotations

from decimal import Decimal

from shared.domain.evidence import (
    EvidenceBundle,
    EvidenceSource,
)
from shared.intelligence.snapshot import IntelligenceSnapshot


class EvidenceFusionEngine:
    """
    Combines intelligence evidence into a normalized bundle.

    This engine DOES NOT make exit decisions.
    It only validates and packages evidence.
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

        return self._build_bundle(
            peak_watch_score,
            microstructure_score,
            market_regime_confidence,
            regime_weight,
        )

    def combine_snapshot(
        self,
        snapshot: IntelligenceSnapshot,
    ) -> EvidenceBundle:
        """
        Build an EvidenceBundle from an IntelligenceSnapshot.

        Missing assessments are treated as zero-score evidence.
        """

        peak = self._extract_score(
            snapshot.peak_watch
        )

        micro = self._extract_score(
            snapshot.microstructure
        )

        regime = self._extract_score(
            snapshot.market_regime
        )

        return self._build_bundle(
            peak,
            micro,
            regime,
            self.DEFAULT_REGIME_WEIGHT,
        )

    def _build_bundle(
        self,
        peak_watch_score: Decimal,
        microstructure_score: Decimal,
        market_regime_confidence: Decimal,
        regime_weight: Decimal,
    ) -> EvidenceBundle:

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
    def _extract_score(
        assessment,
    ) -> Decimal:
        if assessment is None:
            return Decimal("0")

        for attribute in (
            "score",
            "confidence",
            "danger_score",
            "reversal_score",
            "whale_score",
        ):
            if hasattr(assessment, attribute):
                return Decimal(
                    getattr(
                        assessment,
                        attribute,
                    )
                )

        return Decimal("0")

    @staticmethod
    def _validate_score(
        value: Decimal,
        field_name: str,
    ) -> None:
        if value < Decimal("0") or value > Decimal("1"):
            raise ValueError(
                f"{field_name} must be between 0 and 1."
            )

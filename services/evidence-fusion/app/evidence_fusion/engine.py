from __future__ import annotations

from decimal import Decimal

from shared.domain.evidence import (
    EvidenceBundle,
    EvidenceSource,
)


class EvidenceFusionEngine:
    """
    Combines intelligence evidence into a normalized bundle.

    This engine preserves backward compatibility while
    allowing new intelligence engines to be added over time.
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
        whale_confidence: Decimal | None = None,
        funding_confidence: Decimal | None = None,
    ) -> EvidenceBundle:

        if regime_weight is None:
            regime_weight = self.DEFAULT_REGIME_WEIGHT

        if whale_confidence is None:
            whale_confidence = Decimal("0")

        if funding_confidence is None:
            funding_confidence = Decimal("0")

        for name, value in (
            ("peak_watch_score", peak_watch_score),
            ("microstructure_score", microstructure_score),
            ("market_regime_confidence", market_regime_confidence),
            ("regime_weight", regime_weight),
            ("whale_confidence", whale_confidence),
            ("funding_confidence", funding_confidence),
        ):
            self._validate_score(value, name)

        sources = [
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
        ]

        if whale_confidence > Decimal("0"):
            sources.append(
                EvidenceSource(
                    name="whale",
                    score=whale_confidence,
                    confidence=whale_confidence,
                    weight=Decimal("0.10"),
                )
            )

        if funding_confidence > Decimal("0"):
            sources.append(
                EvidenceSource(
                    name="funding",
                    score=funding_confidence,
                    confidence=funding_confidence,
                    weight=Decimal("0.10"),
                )
            )

        return EvidenceBundle(
            sources=tuple(sources),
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

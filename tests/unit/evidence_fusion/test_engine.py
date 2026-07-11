from decimal import Decimal

import pytest

from evidence_fusion.engine import EvidenceFusionEngine


def test_combine_returns_bundle():
    engine = EvidenceFusionEngine()

    bundle = engine.combine(
        peak_watch_score=Decimal("0.80"),
        microstructure_score=Decimal("0.60"),
        market_regime_confidence=Decimal("0.90"),
    )

    assert len(bundle.sources) == 3

    assert bundle.sources[0].name == "peak_watch"
    assert bundle.sources[0].score == Decimal("0.80")
    assert bundle.sources[0].weight == Decimal("0.45")

    assert bundle.sources[1].name == "microstructure"
    assert bundle.sources[1].score == Decimal("0.60")
    assert bundle.sources[1].weight == Decimal("0.35")

    assert bundle.sources[2].name == "market_regime"
    assert bundle.sources[2].score == Decimal("0.90")
    assert bundle.sources[2].weight == Decimal("0.20")

    assert bundle.total_weight() == Decimal("1.00")

    expected = (
        Decimal("0.80") * Decimal("0.45")
        + Decimal("0.60") * Decimal("0.35")
        + Decimal("0.90") * Decimal("0.20")
    )

    expected /= Decimal("1.00")

    assert bundle.weighted_score() == expected


@pytest.mark.parametrize(
    "field,value",
    [
        ("peak_watch_score", Decimal("-0.1")),
        ("peak_watch_score", Decimal("1.1")),
        ("microstructure_score", Decimal("-0.1")),
        ("microstructure_score", Decimal("1.1")),
        ("market_regime_confidence", Decimal("-0.1")),
        ("market_regime_confidence", Decimal("1.1")),
        ("regime_weight", Decimal("-0.1")),
        ("regime_weight", Decimal("1.1")),
    ],
)
def test_invalid_scores_raise(field, value):
    engine = EvidenceFusionEngine()

    kwargs = {
        "peak_watch_score": Decimal("0.5"),
        "microstructure_score": Decimal("0.5"),
        "market_regime_confidence": Decimal("0.5"),
        "regime_weight": Decimal("0.2"),
    }

    kwargs[field] = value

    with pytest.raises(ValueError):
        engine.combine(**kwargs)

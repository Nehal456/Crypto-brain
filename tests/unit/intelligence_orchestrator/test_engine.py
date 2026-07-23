from intelligence_orchestrator.engine import (
    IntelligenceOrchestrator,
)


def test_collect_empty_snapshot():
    orchestrator = IntelligenceOrchestrator()

    snapshot = orchestrator.collect()

    assert snapshot.available_engines() == ()


def test_collect_multiple_assessments():
    orchestrator = IntelligenceOrchestrator()

    snapshot = orchestrator.collect(
        peak_watch=object(),
        whale=object(),
        funding=object(),
        liquidity=object(),
        onchain=object(),
        news=object(),
    )

    assert snapshot.available_engines() == (
        "peak_watch",
        "whale",
        "funding",
        "liquidity",
        "onchain",
        "news",
    )

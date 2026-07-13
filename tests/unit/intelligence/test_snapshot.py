from shared.intelligence.snapshot import IntelligenceSnapshot


def test_empty_snapshot_has_no_engines():
    snapshot = IntelligenceSnapshot()

    assert snapshot.available_engines() == ()


def test_snapshot_reports_available_engines():
    snapshot = IntelligenceSnapshot(
        peak_watch=object(),
        whale=object(),
    )

    assert snapshot.available_engines() == (
        "peak_watch",
        "whale",
    )

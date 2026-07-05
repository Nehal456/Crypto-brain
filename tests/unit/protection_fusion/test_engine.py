import sys
from decimal import Decimal
from pathlib import Path

import pytest


FUSION_APP = (
    Path(__file__).resolve().parents[3]
    / "services"
    / "protection-fusion"
    / "app"
)

sys.path.insert(
    0,
    str(FUSION_APP),
)


from protection_fusion.engine import ProtectionFusionEngine
from shared.domain.enums import (
    PositionState,
    ProtectionState,
)
from shared.domain.position import Position
from shared.domain.protection import ProtectionDecision


def create_position() -> Position:
    return Position(
        position_id="trade-001",
        symbol="BTC/USDT",
        entry_price=Decimal("100"),
        quantity=Decimal("1"),
        peak_price=Decimal("125"),
        current_price=Decimal("125"),
    )


def test_low_evidence_allows_winner_to_run() -> None:
    engine = ProtectionFusionEngine()
    position = create_position()

    assessment = engine.assess(
        position,
        peak_watch_score=Decimal("0.05"),
        microstructure_score=Decimal("0.10"),
    )

    assert assessment.decision is ProtectionDecision.RUN


def test_first_small_pullback_can_remain_watch_only() -> None:
    engine = ProtectionFusionEngine()
    position = create_position()

    position.update_price(Decimal("124.99"))

    assessment = engine.assess(
        position,
        peak_watch_score=Decimal("0.10"),
        microstructure_score=Decimal("0.20"),
    )

    assert assessment.decision is ProtectionDecision.WATCH
    assert position.state is PositionState.OPEN


def test_elevated_combined_danger_does_not_exit_early() -> None:
    engine = ProtectionFusionEngine()
    position = create_position()

    position.update_price(Decimal("124.70"))

    assessment = engine.assess(
        position,
        peak_watch_score=Decimal("0.60"),
        microstructure_score=Decimal("0.60"),
    )

    assert (
        assessment.decision
        is ProtectionDecision.ELEVATED_DANGER
    )

    assert position.state is PositionState.OPEN


def test_strong_combined_evidence_confirms_intelligent_exit() -> None:
    engine = ProtectionFusionEngine()
    position = create_position()

    position.update_price(Decimal("124.20"))

    assessment = engine.assess(
        position,
        peak_watch_score=Decimal("0.85"),
        microstructure_score=Decimal("0.90"),
    )

    assert (
        assessment.decision
        is ProtectionDecision.INTELLIGENT_EXIT
    )

    assert (
        position.protection_state
        is ProtectionState.REVERSAL_CONFIRM
    )


def test_extreme_microstructure_requires_price_confirmation() -> None:
    engine = ProtectionFusionEngine()
    position = create_position()

    assessment = engine.assess(
        position,
        peak_watch_score=Decimal("0.05"),
        microstructure_score=Decimal("0.95"),
    )

    assert (
        assessment.decision
        is not ProtectionDecision.INTELLIGENT_EXIT
    )

    assert position.state is PositionState.OPEN


def test_extreme_microstructure_with_price_confirmation_can_exit() -> None:
    engine = ProtectionFusionEngine()
    position = create_position()

    position.update_price(Decimal("124.80"))

    assessment = engine.assess(
        position,
        peak_watch_score=Decimal("0.25"),
        microstructure_score=Decimal("0.95"),
    )

    assert (
        assessment.decision
        is ProtectionDecision.INTELLIGENT_EXIT
    )


def test_hard_trailing_exit_overrides_low_scores() -> None:
    engine = ProtectionFusionEngine()
    position = create_position()

    position.update_price(Decimal("123.75"))

    assessment = engine.assess(
        position,
        peak_watch_score=Decimal("0.01"),
        microstructure_score=Decimal("0.01"),
    )

    assert (
        assessment.decision
        is ProtectionDecision.HARD_EXIT
    )

    assert (
        position.protection_state
        is ProtectionState.HARD_EXIT
    )


def test_invalid_peak_score_is_rejected() -> None:
    engine = ProtectionFusionEngine()
    position = create_position()

    with pytest.raises(
        ValueError,
        match="peak_watch_score",
    ):
        engine.assess(
            position,
            peak_watch_score=Decimal("1.01"),
            microstructure_score=Decimal("0.50"),
        )


def test_invalid_microstructure_score_is_rejected() -> None:
    engine = ProtectionFusionEngine()
    position = create_position()

    with pytest.raises(
        ValueError,
        match="microstructure_score",
    ):
        engine.assess(
            position,
            peak_watch_score=Decimal("0.50"),
            microstructure_score=Decimal("-0.01"),
        )


def test_closed_position_cannot_start_new_exit_decision() -> None:
    engine = ProtectionFusionEngine()
    position = create_position()

    position.state = PositionState.CLOSED

    assessment = engine.assess(
        position,
        peak_watch_score=Decimal("1"),
        microstructure_score=Decimal("1"),
    )

    assert assessment.decision is ProtectionDecision.WATCH

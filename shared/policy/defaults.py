from decimal import Decimal

from shared.domain.policy import (
    DecisionPolicy,
    PolicyMode,
)

CONSERVATIVE = DecisionPolicy(
    mode=PolicyMode.CONSERVATIVE,
    minimum_confidence=Decimal("0.90"),
    maximum_risk_score=Decimal("0.20"),
    allow_conflicting_signals=False,
)

BALANCED = DecisionPolicy(
    mode=PolicyMode.BALANCED,
    minimum_confidence=Decimal("0.75"),
    maximum_risk_score=Decimal("0.40"),
    allow_conflicting_signals=False,
)

AGGRESSIVE = DecisionPolicy(
    mode=PolicyMode.AGGRESSIVE,
    minimum_confidence=Decimal("0.60"),
    maximum_risk_score=Decimal("0.70"),
    allow_conflicting_signals=True,
)

from __future__ import annotations

from decimal import Decimal

from shared.domain.account import TradingAccount
from shared.domain.decision import (
    DecisionAction,
    DecisionAssessment,
)
from shared.domain.risk import (
    RiskAssessment,
    RiskDecision,
)


class RiskEngine:

    MAX_OPEN_POSITIONS = 5
    MAX_RISK_PER_TRADE = Decimal("0.02")

    def assess(
        self,
        account: TradingAccount,
        decision: DecisionAssessment,
    ) -> RiskAssessment:

        if decision.action is DecisionAction.WAIT:
            return RiskAssessment(
                decision=RiskDecision.REJECT,
                position_size=Decimal("0"),
                maximum_loss=Decimal("0"),
                reason="WAIT decision received.",
            )

        if account.open_positions >= self.MAX_OPEN_POSITIONS:
            return RiskAssessment(
                decision=RiskDecision.REJECT,
                position_size=Decimal("0"),
                maximum_loss=Decimal("0"),
                reason="Maximum open positions reached.",
            )

        if account.available_margin <= Decimal("0"):
            return RiskAssessment(
                decision=RiskDecision.REJECT,
                position_size=Decimal("0"),
                maximum_loss=Decimal("0"),
                reason="No available margin.",
            )

        risk_amount = account.balance * self.MAX_RISK_PER_TRADE

        return RiskAssessment(
            decision=RiskDecision.APPROVE,
            position_size=risk_amount,
            maximum_loss=risk_amount,
            reason="Risk checks passed.",
        )

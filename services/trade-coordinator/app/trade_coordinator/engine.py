from __future__ import annotations

from shared.domain.decision import DecisionAssessment
from shared.domain.risk import RiskAssessment
from shared.domain.portfolio import Portfolio


class TradeCoordinator:
    """
    Coordinates the complete trade approval pipeline.

    Future versions will invoke:
      - AI Reasoning
      - Decision Policy
      - Risk Engine
      - Portfolio Risk
      - Execution Engine
    """

    def evaluate(
        self,
        decision: DecisionAssessment,
        risk: RiskAssessment,
        portfolio_ok: bool,
    ) -> tuple[bool, str]:
        if not portfolio_ok:
            return False, "Portfolio validation failed."

        if risk.decision.value != "approve":
            return False, risk.reason

        return True, "Trade approved."

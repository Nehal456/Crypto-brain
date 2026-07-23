from __future__ import annotations

from decimal import Decimal

from ai_reasoning.engine import AIReasoningEngine
from decision_policy.engine import DecisionPolicyEngine
from intelligence_orchestrator.engine import IntelligenceOrchestrator
from portfolio_risk.engine import PortfolioRiskEngine
from risk_engine.engine import RiskEngine
from trade_coordinator.engine import TradeCoordinator

from shared.domain.pipeline import (
    TradingPipelineRequest,
    TradingPipelineResult,
)
from shared.domain.policy import (
    DecisionPolicy,
    PolicyMode,
)


class SystemBrain:
    """
    Master trading pipeline orchestrator.
    """

    def __init__(self) -> None:
        self.intelligence = IntelligenceOrchestrator()
        self.reasoning = AIReasoningEngine()
        self.policy_engine = DecisionPolicyEngine()
        self.risk_engine = RiskEngine()
        self.portfolio_engine = PortfolioRiskEngine()
        self.trade_coordinator = TradeCoordinator()

    def process(
        self,
        request: TradingPipelineRequest,
    ) -> TradingPipelineResult:

        #
        # Stage 1
        #
        snapshot = self.intelligence.collect(
            tick=request.tick,
        )

        #
        # Stage 2
        #
        decision = self.reasoning.assess(
            snapshot,
        )

        #
        # Stage 3
        #
        policy = DecisionPolicy(
            mode=PolicyMode.BALANCED,
            minimum_confidence=Decimal("0.70"),
            maximum_risk_score=Decimal("0.50"),
            allow_conflicting_signals=False,
        )

        decision = self.policy_engine.evaluate(
            decision,
            policy,
            conflict_ratio=0.0,
        )

        #
        # Stage 4
        #
        risk = self.risk_engine.assess(
            request.account,
            decision,
        )

        #
        # Stage 5
        #
        portfolio_ok, _ = (
            self.portfolio_engine.validate(
                request.portfolio,
            )
        )

        #
        # Stage 6
        #
        approved, message = (
            self.trade_coordinator.evaluate(
                decision,
                risk,
                portfolio_ok,
            )
        )

        return TradingPipelineResult(
            approved=approved,
            message=message,
            decision=decision,
            risk=risk,
            success=True,
            stage="system-brain",
        )

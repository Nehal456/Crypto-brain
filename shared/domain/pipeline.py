from __future__ import annotations

from dataclasses import dataclass

from shared.domain.account import TradingAccount
from shared.domain.decision import DecisionAssessment
from shared.domain.market import PriceTick
from shared.domain.portfolio import Portfolio
from shared.domain.risk import RiskAssessment


@dataclass(frozen=True, slots=True)
class TradingPipelineRequest:
    """
    Input to the SystemBrain pipeline.
    """

    tick: PriceTick
    account: TradingAccount
    portfolio: Portfolio


@dataclass(frozen=True, slots=True)
class TradingPipelineResult:
    """
    Canonical output of the trading pipeline.

    This model preserves backward compatibility while allowing
    SystemBrain to expose additional metadata.
    """

    approved: bool
    message: str

    decision: DecisionAssessment | None = None
    risk: RiskAssessment | None = None

    success: bool = True
    stage: str = "system-brain"

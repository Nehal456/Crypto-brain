from __future__ import annotations

from dataclasses import dataclass

from shared.domain.funding import FundingAssessment
from shared.domain.liquidity import LiquidityAssessment
from shared.domain.market import PriceTick
from shared.domain.news import NewsAssessment
from shared.domain.onchain import OnChainAssessment


@dataclass(frozen=True, slots=True)
class IntelligenceSnapshot:
    """
    Aggregated market intelligence consumed by AIReasoningEngine.
    """

    tick: PriceTick | None = None

    peak_watch: object | None = None
    whale: object | None = None

    funding: FundingAssessment | object | None = None
    liquidity: LiquidityAssessment | object | None = None
    onchain: OnChainAssessment | object | None = None
    news: NewsAssessment | object | None = None

    def available_engines(self) -> tuple[str, ...]:
        """
        Returns the names of all intelligence sources that contributed
        to this snapshot.
        """

        engines: list[str] = []

        if self.peak_watch is not None:
            engines.append("peak_watch")

        if self.whale is not None:
            engines.append("whale")

        if self.funding is not None:
            engines.append("funding")

        if self.liquidity is not None:
            engines.append("liquidity")

        if self.onchain is not None:
            engines.append("onchain")

        if self.news is not None:
            engines.append("news")

        return tuple(engines)

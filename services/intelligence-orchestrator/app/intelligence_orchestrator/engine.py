from __future__ import annotations

from shared.domain.funding import FundingAssessment
from shared.domain.intelligence_snapshot import IntelligenceSnapshot
from shared.domain.liquidity import LiquidityAssessment
from shared.domain.market import PriceTick
from shared.domain.news import NewsAssessment
from shared.domain.onchain import OnChainAssessment


class IntelligenceOrchestrator:
    """
    Aggregates outputs from all intelligence engines.
    """

    def collect(
        self,
        *,
        tick: PriceTick | None = None,
        peak_watch=None,
        whale=None,
        funding: FundingAssessment | object | None = None,
        liquidity: LiquidityAssessment | object | None = None,
        onchain: OnChainAssessment | object | None = None,
        news: NewsAssessment | object | None = None,
    ) -> IntelligenceSnapshot:

        return IntelligenceSnapshot(
            tick=tick,
            peak_watch=peak_watch,
            whale=whale,
            funding=funding,
            liquidity=liquidity,
            onchain=onchain,
            news=news,
        )

    def build_snapshot(
        self,
        *,
        tick: PriceTick,
        peak_watch=None,
        whale=None,
        funding: FundingAssessment | object | None = None,
        liquidity: LiquidityAssessment | object | None = None,
        onchain: OnChainAssessment | object | None = None,
        news: NewsAssessment | object | None = None,
    ) -> IntelligenceSnapshot:

        return self.collect(
            tick=tick,
            peak_watch=peak_watch,
            whale=whale,
            funding=funding,
            liquidity=liquidity,
            onchain=onchain,
            news=news,
        )

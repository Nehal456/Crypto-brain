from __future__ import annotations

from shared.intelligence.snapshot import IntelligenceSnapshot


class IntelligenceOrchestrator:

    def collect(
        self,
        *,
        peak_watch=None,
        microstructure=None,
        market_regime=None,
        whale=None,
        funding=None,
        liquidity=None,
        onchain=None,
    ) -> IntelligenceSnapshot:

        return IntelligenceSnapshot(
            peak_watch=peak_watch,
            microstructure=microstructure,
            market_regime=market_regime,
            whale=whale,
            funding=funding,
            liquidity=liquidity,
            onchain=onchain,
        )

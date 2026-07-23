from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class IntelligenceSnapshot:
    peak_watch: object | None = None
    microstructure: object | None = None
    market_regime: object | None = None
    whale: object | None = None
    funding: object | None = None
    liquidity: object | None = None
    onchain: object | None = None
    news: object | None = None

    def available_engines(self) -> tuple[str, ...]:
        engines: list[str] = []

        if self.peak_watch is not None:
            engines.append("peak_watch")

        if self.microstructure is not None:
            engines.append("microstructure")

        if self.market_regime is not None:
            engines.append("market_regime")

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

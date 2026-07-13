from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class IntelligenceSnapshot:
    """
    Immutable snapshot of every intelligence engine.

    Every engine contributes one immutable assessment.
    """

    peak_watch: Any | None = None
    microstructure: Any | None = None
    market_regime: Any | None = None
    whale: Any | None = None

    def available_engines(self) -> tuple[str, ...]:
        available = []

        if self.peak_watch is not None:
            available.append("peak_watch")

        if self.microstructure is not None:
            available.append("microstructure")

        if self.market_regime is not None:
            available.append("market_regime")

        if self.whale is not None:
            available.append("whale")

        return tuple(available)

from __future__ import annotations

from shared.intelligence.snapshot import IntelligenceSnapshot


class IntelligenceOrchestrator:
    """
    Registry-based orchestrator for intelligence engines.
    """

    def __init__(self) -> None:
        self._engines: dict[str, object] = {}

    def register(
        self,
        name: str,
        assessment: object,
    ) -> None:
        if not name.strip():
            raise ValueError(
                "Engine name must not be empty."
            )

        self._engines[name] = assessment

    def snapshot(self) -> IntelligenceSnapshot:
        return IntelligenceSnapshot(
            peak_watch=self._engines.get("peak_watch"),
            microstructure=self._engines.get("microstructure"),
            market_regime=self._engines.get("market_regime"),
            whale=self._engines.get("whale"),
        )

    def collect(
        self,
        *,
        peak_watch=None,
        microstructure=None,
        market_regime=None,
        whale=None,
    ) -> IntelligenceSnapshot:
        """
        Backward-compatible API.

        Registers supplied assessments and returns a snapshot.
        """

        self.clear()

        if peak_watch is not None:
            self.register("peak_watch", peak_watch)

        if microstructure is not None:
            self.register("microstructure", microstructure)

        if market_regime is not None:
            self.register("market_regime", market_regime)

        if whale is not None:
            self.register("whale", whale)

        return self.snapshot()

    def clear(self) -> None:
        self._engines.clear()

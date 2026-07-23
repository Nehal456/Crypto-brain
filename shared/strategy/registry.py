from __future__ import annotations

from shared.strategy.base import Strategy


class StrategyRegistry:
    """
    Stores available trading strategies.
    """

    def __init__(self) -> None:
        self._strategies: dict[str, Strategy] = {}

    def register(self, strategy: Strategy) -> None:
        if strategy.name in self._strategies:
            raise ValueError(
                f"Strategy '{strategy.name}' already exists."
            )
        self._strategies[strategy.name] = strategy

    def get(self, name: str) -> Strategy:
        return self._strategies[name]

    def names(self) -> list[str]:
        return sorted(self._strategies.keys())

from __future__ import annotations

from abc import ABC, abstractmethod


class Strategy(ABC):
    """
    Base class for every trading strategy.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique strategy name."""

    @abstractmethod
    def evaluate(self, intelligence):
        """
        Convert market intelligence into
        a strategy recommendation.
        """

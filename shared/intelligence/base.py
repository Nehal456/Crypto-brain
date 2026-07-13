from __future__ import annotations

from abc import ABC, abstractmethod


class IntelligenceEngine(ABC):
    """
    Base class implemented by every intelligence engine.

    Every engine analyzes one aspect of the market and
    returns an immutable assessment.
    """

    @abstractmethod
    def assess(self, *args, **kwargs):
        """
        Produce an immutable assessment.

        Each intelligence engine defines its own inputs,
        but every engine exposes the same public method.
        """
        raise NotImplementedError

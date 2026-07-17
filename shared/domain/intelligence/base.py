from __future__ import annotations

from abc import ABC
from dataclasses import dataclass


@dataclass(frozen=True)
class IntelligenceAssessment(ABC):
    """
    Base class for all immutable intelligence assessments.

    Every assessment must identify the market symbol it
    describes. Concrete assessment types extend this class
    with engine-specific fields.
    """

    symbol: str

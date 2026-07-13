from __future__ import annotations

from abc import ABC
from dataclasses import dataclass


@dataclass(frozen=True)
class IntelligenceAssessment(ABC):
    """
    Base class for all immutable intelligence assessments.
    """

    symbol: str

from __future__ import annotations

from decimal import Decimal

from shared.domain.portfolio import Portfolio


class PortfolioRiskEngine:

    MAX_EXPOSURE = Decimal("0.80")
    MAX_OPEN_POSITIONS = 10

    def validate(
        self,
        portfolio: Portfolio,
    ) -> tuple[bool, str]:

        if portfolio.total_exposure > self.MAX_EXPOSURE:
            return (
                False,
                "Portfolio exposure exceeded.",
            )

        if portfolio.open_positions >= self.MAX_OPEN_POSITIONS:
            return (
                False,
                "Maximum portfolio positions reached.",
            )

        return (
            True,
            "Portfolio validation passed.",
        )

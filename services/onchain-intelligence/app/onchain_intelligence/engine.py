from __future__ import annotations

from decimal import Decimal

from shared.domain.onchain import (
    OnChainAssessment,
    OnChainDirection,
)


class OnChainIntelligenceEngine:
    """
    Evaluates exchange fund flows.

    Net Flow = (outflow - inflow) / (outflow + inflow)

    Positive Net Flow
        More coins leaving exchanges
        → Bullish

    Negative Net Flow
        More coins entering exchanges
        → Bearish
    """

    POSITIVE_THRESHOLD = Decimal("0.20")
    NEGATIVE_THRESHOLD = Decimal("-0.20")

    def assess(
        self,
        *,
        symbol: str,
        exchange_inflow: Decimal,
        exchange_outflow: Decimal,
    ) -> OnChainAssessment:

        if not symbol:
            raise ValueError("symbol must not be empty.")

        if exchange_inflow < Decimal("0"):
            raise ValueError(
                "exchange_inflow must be non-negative."
            )

        if exchange_outflow < Decimal("0"):
            raise ValueError(
                "exchange_outflow must be non-negative."
            )

        total = exchange_inflow + exchange_outflow

        if total == Decimal("0"):
            net_flow = Decimal("0")
            confidence = Decimal("0")
            direction = OnChainDirection.NEUTRAL
        else:
            net_flow = (
                exchange_outflow
                - exchange_inflow
            ) / total

            confidence = abs(net_flow)

            if net_flow >= self.POSITIVE_THRESHOLD:
                direction = OnChainDirection.BULLISH
            elif net_flow <= self.NEGATIVE_THRESHOLD:
                direction = OnChainDirection.BEARISH
            else:
                direction = OnChainDirection.NEUTRAL

        return OnChainAssessment(
            symbol=symbol,
            exchange_inflow=exchange_inflow,
            exchange_outflow=exchange_outflow,
            net_flow=net_flow,
            confidence=confidence,
            direction=direction,
        )

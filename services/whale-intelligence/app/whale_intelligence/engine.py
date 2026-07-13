from __future__ import annotations

from decimal import Decimal

from shared.domain.whale import (
    WhaleAssessment,
    WhaleDirection,
)


class WhaleIntelligenceEngine:
    """
    Whale Intelligence Engine v2

    Detects accumulation or distribution using:

    - Buy Volume
    - Sell Volume
    - Exchange Inflow
    - Exchange Outflow
    """

    ACCUMULATION_THRESHOLD = Decimal("0.70")
    DISTRIBUTION_THRESHOLD = Decimal("0.30")

    def assess(
        self,
        *,
        symbol: str,
        buy_volume: Decimal,
        sell_volume: Decimal,
        exchange_inflow: Decimal = Decimal("0"),
        exchange_outflow: Decimal = Decimal("0"),
    ) -> WhaleAssessment:

        if not symbol.strip():
            raise ValueError(
                "symbol must not be empty."
            )

        for name, value in (
            ("buy_volume", buy_volume),
            ("sell_volume", sell_volume),
            ("exchange_inflow", exchange_inflow),
            ("exchange_outflow", exchange_outflow),
        ):
            if value < Decimal("0"):
                raise ValueError(
                    f"{name} cannot be negative."
                )

        total_volume = buy_volume + sell_volume

        if total_volume == Decimal("0"):
            volume_score = Decimal("0.50")
        else:
            volume_score = buy_volume / total_volume

        total_flow = exchange_inflow + exchange_outflow

        if total_flow == Decimal("0"):
            flow_score = Decimal("0.50")
        else:
            flow_score = exchange_outflow / total_flow

        whale_score = (
            volume_score * Decimal("0.70")
            + flow_score * Decimal("0.30")
        )

        confidence = abs(
            whale_score - Decimal("0.50")
        ) * Decimal("2")

        if whale_score >= self.ACCUMULATION_THRESHOLD:
            direction = WhaleDirection.ACCUMULATION
        elif whale_score <= self.DISTRIBUTION_THRESHOLD:
            direction = WhaleDirection.DISTRIBUTION
        else:
            direction = WhaleDirection.NEUTRAL

        return WhaleAssessment(
            symbol=symbol,
            buy_volume=buy_volume,
            sell_volume=sell_volume,
            exchange_inflow=exchange_inflow,
            exchange_outflow=exchange_outflow,
            whale_score=whale_score,
            confidence=confidence,
            direction=direction,
        )

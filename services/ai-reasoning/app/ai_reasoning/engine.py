from __future__ import annotations

from decimal import Decimal

from shared.domain.decision import (
    DecisionAction,
    DecisionAssessment,
    DecisionReason,
    RiskLevel,
)
from shared.domain.funding import FundingDirection
from shared.domain.intelligence_snapshot import IntelligenceSnapshot
from shared.domain.liquidity import LiquidityDirection
from shared.domain.news import NewsSentiment
from shared.domain.onchain import OnChainDirection


class AIReasoningEngine:

    BUY_WEIGHT = Decimal("1.0")
    SELL_WEIGHT = Decimal("1.0")

    def assess(
        self,
        snapshot: IntelligenceSnapshot,
    ) -> DecisionAssessment:

        score = Decimal("0")

        support: list[DecisionReason] = []
        oppose: list[DecisionReason] = []

        #
        # NEWS
        #

        if snapshot.news:

            if snapshot.news.sentiment is NewsSentiment.BULLISH:

                score += self.BUY_WEIGHT

                support.append(
                    DecisionReason(
                        source="News",
                        message="Bullish news sentiment",
                        weight=Decimal("0.80"),
                    )
                )

            elif snapshot.news.sentiment is NewsSentiment.BEARISH:

                score -= self.SELL_WEIGHT

                oppose.append(
                    DecisionReason(
                        source="News",
                        message="Bearish news sentiment",
                        weight=Decimal("0.80"),
                    )
                )

        #
        # FUNDING
        #

        if snapshot.funding:

            if snapshot.funding.direction is FundingDirection.BULLISH:

                score += self.BUY_WEIGHT

                support.append(
                    DecisionReason(
                        source="Funding",
                        message="Funding favors buyers",
                        weight=snapshot.funding.confidence,
                    )
                )

            elif snapshot.funding.direction is FundingDirection.BEARISH:

                score -= self.SELL_WEIGHT

                oppose.append(
                    DecisionReason(
                        source="Funding",
                        message="Funding favors sellers",
                        weight=snapshot.funding.confidence,
                    )
                )

        #
        # LIQUIDITY
        #

        if snapshot.liquidity:

            if snapshot.liquidity.direction is LiquidityDirection.BULLISH:

                score += self.BUY_WEIGHT

                support.append(
                    DecisionReason(
                        source="Liquidity",
                        message="Buy-side liquidity dominates",
                        weight=snapshot.liquidity.confidence,
                    )
                )

            elif snapshot.liquidity.direction is LiquidityDirection.BEARISH:

                score -= self.SELL_WEIGHT

                oppose.append(
                    DecisionReason(
                        source="Liquidity",
                        message="Sell-side liquidity dominates",
                        weight=snapshot.liquidity.confidence,
                    )
                )

        #
        # ON-CHAIN
        #

        if snapshot.onchain:

            if snapshot.onchain.direction is OnChainDirection.BULLISH:

                score += self.BUY_WEIGHT

                support.append(
                    DecisionReason(
                        source="OnChain",
                        message="Net exchange outflow",
                        weight=snapshot.onchain.confidence,
                    )
                )

            elif snapshot.onchain.direction is OnChainDirection.BEARISH:

                score -= self.SELL_WEIGHT

                oppose.append(
                    DecisionReason(
                        source="OnChain",
                        message="Net exchange inflow",
                        weight=snapshot.onchain.confidence,
                    )
                )

        #
        # DECISION
        #

        if score >= Decimal("3"):
            action = DecisionAction.BUY
            confidence = Decimal("0.95")
            risk = RiskLevel.LOW

        elif score >= Decimal("1"):
            action = DecisionAction.BUY
            confidence = Decimal("0.75")
            risk = RiskLevel.MEDIUM

        elif score <= Decimal("-3"):
            action = DecisionAction.SELL
            confidence = Decimal("0.95")
            risk = RiskLevel.LOW

        elif score <= Decimal("-1"):
            action = DecisionAction.SELL
            confidence = Decimal("0.75")
            risk = RiskLevel.MEDIUM

        else:
            action = DecisionAction.WAIT
            confidence = Decimal("0.50")
            risk = RiskLevel.HIGH

        return DecisionAssessment(
            action=action,
            confidence=confidence,
            risk=risk,
            supporting_reasons=tuple(support),
            opposing_reasons=tuple(oppose),
        )

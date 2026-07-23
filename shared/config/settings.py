from decimal import Decimal


class Settings:
    MAX_RISK_PER_TRADE = Decimal("0.02")
    MAX_OPEN_POSITIONS = 5
    MAX_PORTFOLIO_EXPOSURE = Decimal("0.80")
    MIN_DECISION_CONFIDENCE = Decimal("0.70")

    LOG_LEVEL = "INFO"
    PAPER_TRADING = True

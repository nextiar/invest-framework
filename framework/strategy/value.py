"""Value strategy: identify undervalued stocks via PER, PBR, ROE."""
from __future__ import annotations

import pandas as pd

from framework.analysis.fundamentals import FundamentalAnalyzer
from framework.analysis.technicals import TechnicalAnalyzer
from framework.data import FDRClient
from framework.strategy.base import Signal, SignalType, Strategy


class ValueStrategy(Strategy):
    """
    Buy when:
      - PER < max_per  (cheap earnings)
      - PBR < max_pbr  (below book value)
      - ROE > min_roe  (profitable)
      - Price above MA60 (not in freefall)

    Sell when:
      - RSI > 70 or price > 2× MA60 (mean-reversion target hit)
    """

    name = "value"

    def __init__(
        self,
        max_per: float = 12.0,
        max_pbr: float = 1.2,
        min_roe: float = 8.0,
        start_year: str = "2023",
    ) -> None:
        self.max_per = max_per
        self.max_pbr = max_pbr
        self.min_roe = min_roe
        self.start_year = start_year
        self.fdr = FDRClient()

    def evaluate(self, code: str, name: str, price_df: pd.DataFrame) -> Signal | None:
        if price_df.empty or len(price_df) < 60:
            return None

        ta = TechnicalAnalyzer(price_df)
        s = ta.summary()
        price = s["price"]
        ma60 = s["ma60"]
        rsi = s["rsi14"]

        # Pull annual financials
        try:
            finstate = self.fdr.finstate_annual(code)
        except Exception:
            finstate = None

        fa = FundamentalAnalyzer(finstate=finstate)
        fundamentals = fa.summary(price)

        per = fundamentals.get("per")
        pbr = fundamentals.get("pbr")
        roe = fundamentals.get("roe")

        buy_reasons: list[str] = []
        sell_reasons: list[str] = []

        # ── Buy conditions ─────────────────────────────────────────────────
        if per is not None and per < self.max_per and per > 0:
            buy_reasons.append(f"PER={per:.1f} < {self.max_per}")
        if pbr is not None and pbr < self.max_pbr and pbr > 0:
            buy_reasons.append(f"PBR={pbr:.2f} < {self.max_pbr}")
        if roe is not None and roe > self.min_roe:
            buy_reasons.append(f"ROE={roe:.1f}% > {self.min_roe}%")
        if price > ma60:
            buy_reasons.append(f"Price above MA60({ma60:,.0f})")

        # Need at least 3 of 4 fundamental/trend checks
        buy_score = len(buy_reasons) / 4

        # ── Sell conditions ────────────────────────────────────────────────
        if rsi > 70:
            sell_reasons.append(f"RSI={rsi:.0f} overbought")
        if ma60 > 0 and price > 2 * ma60:
            sell_reasons.append("Price > 2× MA60 — mean-reversion target")

        if buy_score >= 0.75 and not sell_reasons:
            return Signal(
                code=code, name=name, signal=SignalType.BUY,
                price=price, reasons=buy_reasons, confidence=buy_score,
                strategy=self.name,
                metadata=fundamentals,
            )
        if sell_reasons:
            return Signal(
                code=code, name=name, signal=SignalType.SELL,
                price=price, reasons=sell_reasons, confidence=0.7,
                strategy=self.name,
            )
        return None

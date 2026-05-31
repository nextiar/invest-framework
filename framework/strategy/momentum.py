"""Momentum strategy: buy stocks showing strong recent price momentum."""
from __future__ import annotations

import pandas as pd

from framework.analysis.technicals import TechnicalAnalyzer
from framework.strategy.base import Signal, SignalType, Strategy


class MomentumStrategy(Strategy):
    """
    Buy when:
      - 20-day ROC > min_roc (strong momentum)
      - Price above MA20 and MA60 (uptrend)
      - RSI between 40–70 (not overbought, has room to run)
      - MACD histogram positive (momentum accelerating)

    Sell when:
      - Price drops below MA20, or RSI > 75, or MACD histogram turns negative
    """

    name = "momentum"

    def __init__(
        self,
        min_roc: float = 5.0,       # minimum 20-day ROC %
        rsi_min: float = 40.0,
        rsi_max: float = 70.0,
    ) -> None:
        self.min_roc = min_roc
        self.rsi_min = rsi_min
        self.rsi_max = rsi_max

    def evaluate(self, code: str, name: str, price_df: pd.DataFrame) -> Signal | None:
        if price_df.empty or len(price_df) < 60:
            return None

        ta = TechnicalAnalyzer(price_df)
        s = ta.summary()

        price = s["price"]
        roc20 = s["roc20"]
        rsi = s["rsi14"]
        ma20 = s["ma20"]
        ma60 = s["ma60"]
        hist = s["macd_hist"]

        buy_reasons: list[str] = []
        sell_reasons: list[str] = []
        watch_reasons: list[str] = []

        # ── Buy conditions ────────────────────────────────────────────────
        if roc20 > self.min_roc:
            buy_reasons.append(f"ROC20={roc20:.1f}% > {self.min_roc}%")
        if price > ma20:
            buy_reasons.append(f"Price above MA20({ma20:,.0f})")
        if price > ma60:
            buy_reasons.append(f"Price above MA60({ma60:,.0f})")
        if self.rsi_min <= rsi <= self.rsi_max:
            buy_reasons.append(f"RSI={rsi:.0f} in range [{self.rsi_min}-{self.rsi_max}]")
        if hist > 0:
            buy_reasons.append(f"MACD histogram positive({hist:.1f})")

        buy_score = len(buy_reasons) / 5  # max 5 conditions

        # ── Sell conditions ───────────────────────────────────────────────
        if price < ma20:
            sell_reasons.append(f"Price below MA20({ma20:,.0f})")
        if rsi > 75:
            sell_reasons.append(f"RSI={rsi:.0f} overbought")
        if hist < 0:
            sell_reasons.append(f"MACD histogram negative({hist:.1f})")

        sell_score = len(sell_reasons) / 3

        # ── Watch conditions ──────────────────────────────────────────────
        if roc20 > 0 and price > ma20:
            watch_reasons.append("Mild uptrend forming")

        # ── Decision ──────────────────────────────────────────────────────
        if buy_score >= 0.6 and sell_score == 0:
            return Signal(
                code=code, name=name, signal=SignalType.BUY,
                price=price, reasons=buy_reasons, confidence=buy_score,
                strategy=self.name,
            )
        if sell_score >= 0.67:
            return Signal(
                code=code, name=name, signal=SignalType.SELL,
                price=price, reasons=sell_reasons, confidence=sell_score,
                strategy=self.name,
            )
        if watch_reasons:
            return Signal(
                code=code, name=name, signal=SignalType.WATCH,
                price=price, reasons=watch_reasons, confidence=0.3,
                strategy=self.name,
            )
        return None

    def screener_filter(self, tech_summary: dict) -> bool:
        return (
            tech_summary.get("roc20", 0) > self.min_roc
            and tech_summary.get("price", 0) > tech_summary.get("ma20", 0)
        )

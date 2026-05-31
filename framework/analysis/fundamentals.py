"""Fundamental analysis helpers using DART and FDR data."""
from __future__ import annotations

import re
from typing import Any

import pandas as pd


def _to_float(val: Any) -> float | None:
    """Parse Korean-formatted numbers like '2,345,678' or '23.5%'."""
    if val is None:
        return None
    s = str(val).replace(",", "").replace("%", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


class FundamentalAnalyzer:
    """Evaluate a stock's fundamental profile from FDR / DART data."""

    def __init__(
        self,
        finstate: pd.DataFrame | list[dict] | None = None,
        dart_finstate: list[dict] | None = None,
    ) -> None:
        self.finstate = finstate  # from FDRClient.finstate_annual()
        self.dart_data = dart_finstate  # from DARTClient.finstate()

    # ── Helper: extract line items ────────────────────────────────────────────

    def _find_item(self, keyword: str, data: pd.DataFrame | None = None) -> float | None:
        df = data if data is not None else (
            self.finstate if isinstance(self.finstate, pd.DataFrame) else None
        )
        if df is None or df.empty:
            return None
        name_col = next((c for c in df.columns if "계정" in c or "item" in c.lower() or "항목" in c), None)
        val_col = df.columns[-1]  # most recent period is usually last column
        if name_col is None:
            return None
        mask = df[name_col].str.contains(keyword, na=False, regex=False)
        rows = df[mask]
        if rows.empty:
            return None
        return _to_float(rows[val_col].iloc[0])

    # ── Key ratios ────────────────────────────────────────────────────────────

    def per(self, price: float, eps: float | None = None) -> float | None:
        """Price-to-Earnings Ratio."""
        eps = eps or self._find_item("EPS") or self._find_item("주당순이익")
        if eps and eps > 0:
            return round(price / eps, 2)
        return None

    def pbr(self, price: float, bps: float | None = None) -> float | None:
        """Price-to-Book Ratio."""
        bps = bps or self._find_item("BPS") or self._find_item("주당순자산")
        if bps and bps > 0:
            return round(price / bps, 2)
        return None

    def roe(self) -> float | None:
        """Return on Equity (%)."""
        return self._find_item("ROE") or self._find_item("자기자본이익률")

    def debt_ratio(self) -> float | None:
        """Debt-to-Equity ratio (%)."""
        return self._find_item("부채비율") or self._find_item("Debt/Equity")

    def operating_margin(self) -> float | None:
        """Operating profit margin (%)."""
        return self._find_item("영업이익률")

    def summary(self, price: float) -> dict:
        return {
            "per": self.per(price),
            "pbr": self.pbr(price),
            "roe": self.roe(),
            "debt_ratio": self.debt_ratio(),
            "operating_margin": self.operating_margin(),
        }

    # ── Quality checks ────────────────────────────────────────────────────────

    def is_value_candidate(
        self,
        price: float,
        max_per: float = 15.0,
        max_pbr: float = 1.5,
        min_roe: float = 8.0,
    ) -> bool:
        per = self.per(price)
        pbr = self.pbr(price)
        roe = self.roe()
        checks = []
        if per is not None:
            checks.append(per < max_per)
        if pbr is not None:
            checks.append(pbr < max_pbr)
        if roe is not None:
            checks.append(roe > min_roe)
        return len(checks) > 0 and all(checks)

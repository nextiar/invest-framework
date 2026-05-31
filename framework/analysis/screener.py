"""Stock screener: filter a universe by technical and fundamental criteria."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import pandas as pd

from framework.data import FDRClient
from framework.analysis.technicals import TechnicalAnalyzer


@dataclass
class ScreenerConfig:
    market: str = "KOSPI"
    lookback_days: int = 120          # price history window
    start_year: str = "2024"
    min_close: int = 1_000            # filter penny stocks
    max_stocks: int = 200             # cap universe size for speed
    filters: list[Callable[[dict], bool]] = field(default_factory=list)


class Screener:
    """Filter a market universe and return a ranked DataFrame of candidates."""

    def __init__(self, config: ScreenerConfig | None = None) -> None:
        self.cfg = config or ScreenerConfig()
        self.fdr = FDRClient()

    def run(self, strategy_filter: Callable[[dict], bool] | None = None) -> pd.DataFrame:
        """
        Run the screen and return candidates sorted by momentum (ROC20 desc).

        *strategy_filter* is a callable that receives a tech summary dict
        and returns True to include the stock.
        """
        universe = self._load_universe()
        results = []
        for _, row in universe.iterrows():
            code = str(row.get("Code", row.get("종목코드", ""))).zfill(6)
            name = row.get("Name", row.get("종목명", code))
            try:
                df = self.fdr.price(code, start=self.cfg.start_year)
                if df.empty or len(df) < 60:
                    continue
                ta = TechnicalAnalyzer(df)
                summary = ta.summary()
                summary["code"] = code
                summary["name"] = name
                # Apply all filters
                all_filters = list(self.cfg.filters)
                if strategy_filter:
                    all_filters.append(strategy_filter)
                if all(f(summary) for f in all_filters):
                    results.append(summary)
            except Exception:
                continue

        if not results:
            return pd.DataFrame()

        out = pd.DataFrame(results)
        out = out.sort_values("roc20", ascending=False)
        cols = ["code", "name", "price", "roc20", "rsi14", "macd_hist", "ma5", "ma20", "bb_pct"]
        available = [c for c in cols if c in out.columns]
        return out[available].reset_index(drop=True)

    def _load_universe(self) -> pd.DataFrame:
        df = self.fdr.listing(self.cfg.market)
        if "Close" in df.columns:
            df = df[df["Close"] >= self.cfg.min_close]
        return df.head(self.cfg.max_stocks)

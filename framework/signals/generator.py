"""Run a strategy across a universe and collect signals."""
from __future__ import annotations

import pandas as pd
from rich.console import Console
from rich.table import Table

from framework.analysis.screener import Screener, ScreenerConfig
from framework.data import FDRClient
from framework.strategy.base import Signal, SignalType, Strategy

console = Console()


class SignalGenerator:
    """Orchestrates screening → strategy evaluation → signal display."""

    def __init__(self, strategy: Strategy, config: ScreenerConfig | None = None) -> None:
        self.strategy = strategy
        self.config = config or ScreenerConfig()
        self.fdr = FDRClient()

    def run(self, codes: list[str] | None = None) -> list[Signal]:
        """
        Generate signals for *codes* (or run the screener if omitted).
        Returns all non-None signals sorted by confidence desc.
        """
        if codes:
            targets = self._load_named(codes)
        else:
            screener = Screener(self.config)
            candidates = screener.run(strategy_filter=self.strategy.screener_filter)
            targets = list(zip(candidates["code"].tolist(), candidates["name"].tolist()))

        signals: list[Signal] = []
        for code, name in targets:
            try:
                df = self.fdr.price(code, start=self.config.start_year)
                sig = self.strategy.evaluate(code, name, df)
                if sig is not None:
                    signals.append(sig)
            except Exception:
                continue

        signals.sort(key=lambda s: s.confidence, reverse=True)
        return signals

    def print_signals(self, signals: list[Signal]) -> None:
        """Render signals as a Rich table."""
        buy = [s for s in signals if s.signal == SignalType.BUY]
        sell = [s for s in signals if s.signal == SignalType.SELL]
        watch = [s for s in signals if s.signal == SignalType.WATCH]

        for group, title, style in [
            (buy, "BUY Signals", "green"),
            (sell, "SELL Signals", "red"),
            (watch, "WATCH List", "yellow"),
        ]:
            if not group:
                continue
            t = Table(title=f"[bold {style}]{title}[/]", show_lines=True)
            t.add_column("Code", style="cyan", width=8)
            t.add_column("Name", width=16)
            t.add_column("Price", justify="right")
            t.add_column("Conf", justify="right")
            t.add_column("Reasons")
            for s in group:
                t.add_row(
                    s.code,
                    s.name,
                    f"{s.price:,.0f}",
                    f"{s.confidence:.0%}",
                    "\n".join(s.reasons),
                )
            console.print(t)

    def _load_named(self, codes: list[str]) -> list[tuple[str, str]]:
        """Resolve code → (code, name) pairs."""
        try:
            listing = self.fdr.listing(self.config.market)
            code_col = next((c for c in listing.columns if "Code" in c or "종목코드" in c), None)
            name_col = next((c for c in listing.columns if "Name" in c or "종목명" in c), None)
            if code_col and name_col:
                mapping = dict(zip(listing[code_col].astype(str).str.zfill(6), listing[name_col]))
                return [(c.zfill(6), mapping.get(c.zfill(6), c)) for c in codes]
        except Exception:
            pass
        return [(c.zfill(6), c) for c in codes]

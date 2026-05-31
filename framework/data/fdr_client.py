"""Wrapper around the `fdr` CLI from invest-skills/fdr."""
import json
import subprocess
from io import StringIO
from typing import Literal

import pandas as pd


def _run(args: list[str]) -> str:
    result = subprocess.run(["fdr"] + args, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"fdr error: {result.stderr.strip()}")
    return result.stdout.strip()


class FDRClient:
    """Access FinanceDataReader data via the `fdr` CLI."""

    # ── Price data ────────────────────────────────────────────────────────────

    def price(
        self,
        symbol: str,
        start: str,
        end: str | None = None,
    ) -> pd.DataFrame:
        """Return OHLCV DataFrame for *symbol* from *start* to *end*."""
        args = ["price", symbol, "-s", start, "-f", "csv"]
        if end:
            args += ["-e", end]
        csv = _run(args)
        df = pd.read_csv(StringIO(csv), index_col=0, parse_dates=True)
        df.index.name = "Date"
        df.columns = [c.strip() for c in df.columns]
        return df

    # ── Snapshot / financial statements ───────────────────────────────────────

    def finstate_annual(self, code: str) -> pd.DataFrame:
        """Annual financial statements from Naver Finance."""
        return self._snap(f"NAVER/FINSTATE/{code}")

    def finstate_quarterly(self, code: str) -> pd.DataFrame:
        """Quarterly consolidated financials from Naver Finance."""
        return self._snap(f"NAVER/FINSTATE-2Q/{code}")

    def index_constituents(self, index_code: str = "1001") -> pd.DataFrame:
        """Stocks in a KRX index (default 1001 = KOSPI)."""
        return self._snap(f"KRX/INDEX/STOCK/{index_code}")

    def _snap(self, path: str) -> pd.DataFrame:
        csv = _run(["snap", path, "-f", "csv"])
        return pd.read_csv(StringIO(csv))

    # ── Stock listings ────────────────────────────────────────────────────────

    def listing(
        self,
        market: Literal["KRX", "KOSPI", "KOSDAQ", "KONEX", "ETF/KR"] = "KOSPI",
    ) -> pd.DataFrame:
        """Return the full stock list for *market*."""
        csv = _run(["listing", market, "-f", "csv"])
        return pd.read_csv(StringIO(csv), dtype={"Code": str})

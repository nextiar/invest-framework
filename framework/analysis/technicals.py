"""Technical indicator calculations on OHLCV DataFrames."""
import numpy as np
import pandas as pd


class TechnicalAnalyzer:
    """Compute common technical indicators from an OHLCV DataFrame."""

    def __init__(self, df: pd.DataFrame) -> None:
        # Normalise column names to title-case
        self.df = df.copy()
        self.df.columns = [c.title() for c in self.df.columns]
        if "Close" not in self.df.columns:
            raise ValueError("DataFrame must have a 'Close' column")

    # ── Moving averages ───────────────────────────────────────────────────────

    def ma(self, window: int) -> pd.Series:
        return self.df["Close"].rolling(window).mean()

    def ema(self, window: int) -> pd.Series:
        return self.df["Close"].ewm(span=window, adjust=False).mean()

    # ── Momentum ──────────────────────────────────────────────────────────────

    def rsi(self, window: int = 14) -> pd.Series:
        delta = self.df["Close"].diff()
        gain = delta.clip(lower=0).rolling(window).mean()
        loss = (-delta.clip(upper=0)).rolling(window).mean()
        rs = gain / loss.replace(0, np.nan)
        return 100 - (100 / (1 + rs))

    def macd(
        self,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9,
    ) -> pd.DataFrame:
        ema_fast = self.ema(fast)
        ema_slow = self.ema(slow)
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        return pd.DataFrame(
            {"MACD": macd_line, "Signal": signal_line, "Histogram": histogram}
        )

    def rate_of_change(self, window: int = 20) -> pd.Series:
        return self.df["Close"].pct_change(window) * 100

    # ── Volatility ────────────────────────────────────────────────────────────

    def bollinger_bands(
        self, window: int = 20, std_dev: float = 2.0
    ) -> pd.DataFrame:
        mid = self.df["Close"].rolling(window).mean()
        std = self.df["Close"].rolling(window).std()
        return pd.DataFrame(
            {
                "Upper": mid + std_dev * std,
                "Mid": mid,
                "Lower": mid - std_dev * std,
                "BandWidth": (2 * std_dev * std) / mid * 100,
            }
        )

    def atr(self, window: int = 14) -> pd.Series:
        h = self.df.get("High", self.df["Close"])
        l = self.df.get("Low", self.df["Close"])
        c_prev = self.df["Close"].shift(1)
        tr = pd.concat(
            [h - l, (h - c_prev).abs(), (l - c_prev).abs()], axis=1
        ).max(axis=1)
        return tr.rolling(window).mean()

    # ── Volume ────────────────────────────────────────────────────────────────

    def volume_ratio(self, window: int = 20) -> pd.Series:
        """Current volume vs *window*-day average."""
        if "Volume" not in self.df.columns:
            return pd.Series(dtype=float)
        avg = self.df["Volume"].rolling(window).mean()
        return self.df["Volume"] / avg

    # ── Summary snapshot ──────────────────────────────────────────────────────

    def summary(self) -> dict:
        """Latest values of key indicators as a flat dict."""
        close = self.df["Close"]
        rsi = self.rsi()
        macd_df = self.macd()
        bb = self.bollinger_bands()

        price = close.iloc[-1]
        upper = bb["Upper"].iloc[-1]
        lower = bb["Lower"].iloc[-1]

        return {
            "price": round(price, 2),
            "ma5": round(self.ma(5).iloc[-1], 2),
            "ma20": round(self.ma(20).iloc[-1], 2),
            "ma60": round(self.ma(60).iloc[-1], 2),
            "rsi14": round(rsi.iloc[-1], 1),
            "macd": round(macd_df["MACD"].iloc[-1], 2),
            "macd_signal": round(macd_df["Signal"].iloc[-1], 2),
            "macd_hist": round(macd_df["Histogram"].iloc[-1], 2),
            "bb_upper": round(upper, 2),
            "bb_lower": round(lower, 2),
            "bb_pct": round((price - lower) / (upper - lower) * 100, 1) if upper != lower else 50.0,
            "roc20": round(self.rate_of_change(20).iloc[-1], 2),
            "vol_ratio": round(self.volume_ratio().iloc[-1], 2) if "Volume" in self.df.columns else None,
        }

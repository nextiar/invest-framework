"""Base classes for investment strategies."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

import pandas as pd


class SignalType(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"
    WATCH = "WATCH"    # on watchlist but no action yet


@dataclass
class Signal:
    code: str
    name: str
    signal: SignalType
    price: float
    reasons: list[str]
    confidence: float          # 0.0–1.0
    strategy: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: dict[str, Any] = field(default_factory=dict)

    def __str__(self) -> str:
        reasons = "; ".join(self.reasons)
        return (
            f"[{self.signal.value}] {self.name} ({self.code}) "
            f"@ {self.price:,.0f}  conf={self.confidence:.0%}  — {reasons}"
        )


class Strategy(ABC):
    """Abstract base for all investment strategies."""

    name: str = "base"

    @abstractmethod
    def evaluate(self, code: str, name: str, price_df: pd.DataFrame) -> Signal | None:
        """Evaluate one stock and return a Signal or None to skip."""
        ...

    def screener_filter(self, tech_summary: dict) -> bool:
        """Pre-screening filter used by Screener. Override to narrow the universe."""
        return True

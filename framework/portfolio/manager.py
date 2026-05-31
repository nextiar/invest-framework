"""Portfolio state management — tracks positions and P&L."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class Position:
    code: str
    name: str
    qty: int
    avg_price: float
    entry_date: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))

    @property
    def book_value(self) -> float:
        return self.qty * self.avg_price

    def pnl(self, current_price: float) -> float:
        return (current_price - self.avg_price) * self.qty

    def pnl_pct(self, current_price: float) -> float:
        return (current_price - self.avg_price) / self.avg_price * 100


class Portfolio:
    """Persistent portfolio tracker backed by a JSON file."""

    def __init__(self, path: str | Path = "portfolio.json") -> None:
        self.path = Path(path)
        self._positions: dict[str, Position] = {}
        self._cash: float = 0.0
        self._load()

    # ── Public API ─────────────────────────────────────────────────────────────

    @property
    def positions(self) -> dict[str, Position]:
        return dict(self._positions)

    @property
    def cash(self) -> float:
        return self._cash

    def set_cash(self, amount: float) -> None:
        self._cash = amount
        self._save()

    def add_position(self, code: str, name: str, qty: int, price: float) -> None:
        if code in self._positions:
            pos = self._positions[code]
            total_qty = pos.qty + qty
            pos.avg_price = (pos.avg_price * pos.qty + price * qty) / total_qty
            pos.qty = total_qty
        else:
            self._positions[code] = Position(code=code, name=name, qty=qty, avg_price=price)
        self._cash -= qty * price
        self._save()

    def remove_position(self, code: str, qty: int, price: float) -> None:
        if code not in self._positions:
            raise ValueError(f"No position for {code}")
        pos = self._positions[code]
        if qty >= pos.qty:
            del self._positions[code]
        else:
            pos.qty -= qty
        self._cash += qty * price
        self._save()

    def total_book_value(self) -> float:
        return sum(p.book_value for p in self._positions.values())

    def summary(self, prices: dict[str, float] | None = None) -> list[dict]:
        rows = []
        for code, pos in self._positions.items():
            cur = prices.get(code) if prices else None
            row: dict[str, Any] = {
                "code": code,
                "name": pos.name,
                "qty": pos.qty,
                "avg_price": pos.avg_price,
                "book_value": pos.book_value,
                "entry_date": pos.entry_date,
            }
            if cur is not None:
                row["current_price"] = cur
                row["pnl"] = round(pos.pnl(cur), 0)
                row["pnl_pct"] = round(pos.pnl_pct(cur), 2)
            rows.append(row)
        return rows

    # ── Persistence ────────────────────────────────────────────────────────────

    def _load(self) -> None:
        if not self.path.exists():
            return
        data = json.loads(self.path.read_text())
        self._cash = data.get("cash", 0.0)
        for p in data.get("positions", []):
            pos = Position(**p)
            self._positions[pos.code] = pos

    def _save(self) -> None:
        data = {
            "cash": self._cash,
            "positions": [asdict(p) for p in self._positions.values()],
        }
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2))

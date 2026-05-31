"""Position sizing and risk management rules."""
from __future__ import annotations

from framework.portfolio.manager import Portfolio


class RiskManager:
    """Enforce position sizing and concentration limits."""

    def __init__(
        self,
        portfolio: Portfolio,
        max_position_pct: float = 0.10,   # max 10% in one stock
        max_positions: int = 15,
        stop_loss_pct: float = -0.08,     # -8% hard stop
        take_profit_pct: float = 0.20,    # +20% take profit
    ) -> None:
        self.portfolio = portfolio
        self.max_position_pct = max_position_pct
        self.max_positions = max_positions
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct

    def max_buy_amount(self, total_assets: float) -> float:
        """Maximum KRW amount allowed for a single new position."""
        return total_assets * self.max_position_pct

    def suggested_qty(self, price: float, total_assets: float) -> int:
        """Whole shares to buy without exceeding the position limit."""
        budget = self.max_buy_amount(total_assets)
        cash = self.portfolio.cash
        usable = min(budget, cash * 0.95)  # keep 5% cash buffer
        return max(0, int(usable // price))

    def check_stop_loss(
        self, current_prices: dict[str, float]
    ) -> list[dict]:
        """Return positions that have breached the stop-loss threshold."""
        alerts = []
        for code, pos in self.portfolio.positions.items():
            price = current_prices.get(code)
            if price is None:
                continue
            pct = pos.pnl_pct(price) / 100
            if pct <= self.stop_loss_pct:
                alerts.append({
                    "code": code,
                    "name": pos.name,
                    "pnl_pct": round(pct * 100, 2),
                    "action": "STOP_LOSS",
                })
            elif pct >= self.take_profit_pct:
                alerts.append({
                    "code": code,
                    "name": pos.name,
                    "pnl_pct": round(pct * 100, 2),
                    "action": "TAKE_PROFIT",
                })
        return alerts

    def can_add_position(self) -> tuple[bool, str]:
        n = len(self.portfolio.positions)
        if n >= self.max_positions:
            return False, f"Portfolio full ({n}/{self.max_positions} positions)"
        return True, ""

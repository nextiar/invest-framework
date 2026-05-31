"""Wrapper around the `kis_utils` CLI from invest-skills/kis."""
import json
import subprocess
from typing import Any


def _run(args: list[str], pretty: bool = False) -> Any:
    cmd = ["kis_utils"] + args
    if pretty:
        cmd.append("--pretty")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"kis_utils error: {result.stderr.strip()}")
    text = result.stdout.strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


class KISClient:
    """Access KIS (Korea Investment & Securities) via the `kis_utils` CLI."""

    def current_price(self, code: str) -> dict:
        """Real-time quote for *code*."""
        return _run(["price", code])

    def ohlcv_daily(self, code: str) -> Any:
        """Daily candlestick data for *code*."""
        return _run(["daily", code])

    def balance(self) -> dict:
        """Account balance and current holdings."""
        return _run(["balance"])

    def order_history(self) -> list[dict]:
        """Recent 7-day order and execution history."""
        result = _run(["history"])
        return result if isinstance(result, list) else []

    def buyable_qty(self, code: str, price: int = 0) -> dict:
        """Maximum purchasable quantity at *price* (0 = market)."""
        return _run(["buyable", "-p", str(price), code])

    def place_order(
        self,
        code: str,
        side: str,       # "buy" or "sell"
        qty: int,
        price: int = 0,  # 0 = market order
    ) -> dict:
        """
        Submit an order. Always call with an explicit user confirmation
        step before invoking this — see framework.cli.order.
        """
        return _run(["order", code, "--type", side, "--qty", str(qty), "--price", str(price)])

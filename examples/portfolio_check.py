"""
Portfolio check: show current holdings P&L and risk alerts.

Run:
    uv run python examples/portfolio_check.py
"""
from framework.data import KISClient
from framework.portfolio.manager import Portfolio
from framework.portfolio.risk import RiskManager

portfolio = Portfolio("portfolio.json")
risk = RiskManager(portfolio)

# Fetch current prices via KIS
kis = KISClient()
positions = portfolio.positions
prices = {}
for code in positions:
    try:
        q = kis.current_price(code)
        prices[code] = float(q.get("stck_prpr", 0))
    except Exception:
        pass

# P&L summary
print("=== Portfolio Summary ===")
for row in portfolio.summary(prices):
    pnl = row.get("pnl_pct", "?")
    sign = "+" if isinstance(pnl, float) and pnl >= 0 else ""
    print(f"  {row['code']} {row['name']:12s}  qty={row['qty']}  avg={row['avg_price']:,.0f}  pnl={sign}{pnl}%")

print(f"\n  Cash    : {portfolio.cash:,.0f} KRW")
print(f"  Holdings: {portfolio.total_book_value():,.0f} KRW")

# Risk alerts
alerts = risk.check_stop_loss(prices)
if alerts:
    print("\n=== ⚠  Risk Alerts ===")
    for a in alerts:
        print(f"  [{a['action']}] {a['name']} ({a['code']})  P&L={a['pnl_pct']}%")
else:
    print("\nNo risk alerts.")

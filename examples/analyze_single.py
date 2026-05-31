"""
Analyze a single stock in detail.

Run:
    uv run python examples/analyze_single.py 005930
"""
import sys

from framework.analysis.fundamentals import FundamentalAnalyzer
from framework.analysis.technicals import TechnicalAnalyzer
from framework.data import DARTClient, FDRClient
from framework.strategy.momentum import MomentumStrategy

code = sys.argv[1] if len(sys.argv) > 1 else "005930"
code = code.zfill(6)

fdr = FDRClient()
dart = DARTClient()

# Price & technicals
df = fdr.price(code, start="2024")
ta = TechnicalAnalyzer(df)
print("=== Technical Summary ===")
for k, v in ta.summary().items():
    print(f"  {k:15s}: {v}")

# Signal from momentum strategy
strategy = MomentumStrategy()
signal = strategy.evaluate(code, code, df)
print(f"\n=== Signal ===")
print(signal or "No signal")

# Fundamentals
print("\n=== Annual Financials (Naver) ===")
try:
    finstate = fdr.finstate_annual(code)
    fa = FundamentalAnalyzer(finstate=finstate)
    for k, v in fa.summary(ta.summary()["price"]).items():
        print(f"  {k:15s}: {v}")
except Exception as e:
    print(f"  (unavailable: {e})")

# DART company overview
print("\n=== DART Company Info ===")
try:
    info = dart.company(code)
    print(info)
except Exception as e:
    print(f"  (unavailable: {e})")

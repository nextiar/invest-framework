"""
Quick-start demo: generate momentum signals for KOSPI top-50 stocks.

Run:
    uv run python examples/quick_start.py
"""
from framework.analysis.screener import ScreenerConfig
from framework.signals.generator import SignalGenerator
from framework.strategy.momentum import MomentumStrategy

strategy = MomentumStrategy(min_roc=5.0, rsi_min=40.0, rsi_max=70.0)
config = ScreenerConfig(market="KOSPI", start_year="2024", max_stocks=50)

gen = SignalGenerator(strategy=strategy, config=config)
signals = gen.run()
gen.print_signals(signals)

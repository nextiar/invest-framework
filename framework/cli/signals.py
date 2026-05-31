"""CLI: generate buy/sell signals from a strategy."""
import argparse

from framework.analysis.screener import ScreenerConfig
from framework.signals.generator import SignalGenerator
from framework.strategy.momentum import MomentumStrategy
from framework.strategy.value import ValueStrategy

STRATEGIES = {"momentum": MomentumStrategy, "value": ValueStrategy}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate investment signals")
    parser.add_argument("--strategy", choices=list(STRATEGIES), default="momentum")
    parser.add_argument("--market", default="KOSPI")
    parser.add_argument("--max", type=int, default=50, dest="max_stocks",
                        help="Universe size to scan")
    parser.add_argument("--start", default="2024")
    parser.add_argument("--codes", nargs="*",
                        help="Specific codes to evaluate (skips screener)")
    args = parser.parse_args()

    strategy = STRATEGIES[args.strategy]()
    cfg = ScreenerConfig(
        market=args.market,
        start_year=args.start,
        max_stocks=args.max_stocks,
    )
    gen = SignalGenerator(strategy=strategy, config=cfg)
    signals = gen.run(codes=args.codes)

    if not signals:
        print("No signals generated.")
        return

    gen.print_signals(signals)
    print(f"\nTotal signals: {len(signals)}")


if __name__ == "__main__":
    main()

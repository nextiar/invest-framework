"""CLI: screen the market for strategy candidates."""
import argparse

from framework.analysis.screener import Screener, ScreenerConfig
from framework.strategy.momentum import MomentumStrategy
from framework.strategy.value import ValueStrategy

STRATEGIES = {"momentum": MomentumStrategy, "value": ValueStrategy}


def main() -> None:
    parser = argparse.ArgumentParser(description="Screen KOSPI/KOSDAQ for candidates")
    parser.add_argument("--strategy", choices=list(STRATEGIES), default="momentum")
    parser.add_argument("--market", default="KOSPI", choices=["KOSPI", "KOSDAQ", "KRX"])
    parser.add_argument("--max", type=int, default=100, dest="max_stocks")
    parser.add_argument("--start", default="2024")
    args = parser.parse_args()

    strategy = STRATEGIES[args.strategy]()
    cfg = ScreenerConfig(
        market=args.market,
        start_year=args.start,
        max_stocks=args.max_stocks,
    )
    screener = Screener(cfg)
    df = screener.run(strategy_filter=strategy.screener_filter)

    if df.empty:
        print("No candidates found.")
        return

    try:
        from rich.console import Console
        from rich.table import Table

        console = Console()
        t = Table(title=f"[bold]{args.strategy.upper()} screen — {args.market}[/]", show_lines=True)
        for col in df.columns:
            t.add_column(col, justify="right" if col not in ("code", "name") else "left")
        for _, row in df.iterrows():
            t.add_row(*[str(v) for v in row])
        console.print(t)
    except ImportError:
        print(df.to_string(index=False))


if __name__ == "__main__":
    main()

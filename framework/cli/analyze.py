"""CLI: deep analysis of a single stock."""
import argparse
from datetime import date

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from framework.analysis.fundamentals import FundamentalAnalyzer
from framework.analysis.technicals import TechnicalAnalyzer
from framework.data import DARTClient, FDRClient

console = Console()


def main() -> None:
    parser = argparse.ArgumentParser(description="Full analysis of a single stock")
    parser.add_argument("code", help="Stock code, e.g. 005930")
    parser.add_argument("--start", default=str(date.today().year - 1))
    parser.add_argument("--year", type=int, default=date.today().year - 1,
                        help="Fiscal year for financial statements")
    args = parser.parse_args()

    code = args.code.zfill(6)
    fdr = FDRClient()
    dart = DARTClient()

    # ── Price & technicals ─────────────────────────────────────────────────────
    console.print(f"\n[bold cyan]Fetching price data for {code}...[/]")
    try:
        df = fdr.price(code, start=args.start)
        ta = TechnicalAnalyzer(df)
        tech = ta.summary()
    except Exception as e:
        console.print(f"[red]Price fetch failed: {e}[/]")
        return

    tech_table = Table(title="Technical Indicators", show_lines=True)
    tech_table.add_column("Indicator")
    tech_table.add_column("Value", justify="right")
    tech_table.add_column("Signal")

    def signal_str(label: str, value: float | None) -> str:
        if value is None:
            return "-"
        if label == "rsi14":
            if value < 30: return "[green]Oversold[/]"
            if value > 70: return "[red]Overbought[/]"
            return "Neutral"
        if label == "macd_hist":
            return "[green]Bullish[/]" if value > 0 else "[red]Bearish[/]"
        if label == "bb_pct":
            if value < 20: return "[green]Near lower band[/]"
            if value > 80: return "[red]Near upper band[/]"
            return "Mid range"
        return ""

    for key, label in [
        ("price", "Current Price"),
        ("ma5", "MA5"),
        ("ma20", "MA20"),
        ("ma60", "MA60"),
        ("rsi14", "RSI(14)"),
        ("macd_hist", "MACD Histogram"),
        ("bb_pct", "BB %B"),
        ("roc20", "ROC(20) %"),
        ("vol_ratio", "Volume Ratio"),
    ]:
        val = tech.get(key)
        fmt = f"{val:,.2f}" if isinstance(val, float) else str(val)
        tech_table.add_row(label, fmt, signal_str(key, val))

    console.print(tech_table)

    # ── Fundamentals from FDR ──────────────────────────────────────────────────
    console.print(f"\n[bold cyan]Fetching fundamentals for {code}...[/]")
    try:
        finstate = fdr.finstate_annual(code)
        fa = FundamentalAnalyzer(finstate=finstate)
        fund = fa.summary(tech["price"])

        fund_table = Table(title="Fundamental Snapshot (Naver Finance)", show_lines=True)
        fund_table.add_column("Metric")
        fund_table.add_column("Value", justify="right")
        for k, v in fund.items():
            fund_table.add_row(k.upper(), str(v) if v is not None else "N/A")
        console.print(fund_table)
    except Exception as e:
        console.print(f"[yellow]Fundamentals unavailable: {e}[/]")

    # ── DART disclosures ───────────────────────────────────────────────────────
    console.print(f"\n[bold cyan]Recent DART disclosures for {code}...[/]")
    try:
        company = dart.company(code)
        if company:
            console.print(Panel(str(company), title="Company Overview"))
        disclosures = dart.disclosures(code, start=f"{args.year}-01-01", kind="A")
        if disclosures:
            disc_table = Table(title="Recent Major Filings", show_lines=True)
            disc_table.add_column("Date")
            disc_table.add_column("Title")
            for d in disclosures[:5]:
                disc_table.add_row(
                    str(d.get("rcept_dt", "")),
                    str(d.get("report_nm", "")),
                )
            console.print(disc_table)
    except Exception as e:
        console.print(f"[yellow]DART data unavailable: {e}[/]")


if __name__ == "__main__":
    main()

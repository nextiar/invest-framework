"""CLI: place a KIS order with mandatory human confirmation."""
import argparse
import sys

from rich.console import Console
from rich.panel import Panel

from framework.data import KISClient

console = Console()


def main() -> None:
    parser = argparse.ArgumentParser(description="Place a KIS order (requires confirmation)")
    parser.add_argument("code", help="Stock code, e.g. 005930")
    parser.add_argument("side", choices=["buy", "sell"])
    parser.add_argument("--qty", type=int, required=True)
    parser.add_argument("--price", type=int, default=0,
                        help="Limit price in KRW; 0 = market order")
    args = parser.parse_args()

    code = args.code.zfill(6)
    kis = KISClient()

    # Show current price before confirming
    try:
        quote = kis.current_price(code)
        cur = quote.get("stck_prpr") or quote.get("output", {}).get("stck_prpr", "?")
        console.print(f"\n[bold]Current price of {code}:[/] {cur} KRW")
    except Exception:
        console.print("[yellow]Could not fetch current price.[/]")

    order_type = "Market" if args.price == 0 else f"Limit @ {args.price:,} KRW"
    summary = (
        f"  Code  : {code}\n"
        f"  Side  : {args.side.upper()}\n"
        f"  Qty   : {args.qty:,} shares\n"
        f"  Type  : {order_type}\n"
        f"  Est.  : ~{args.qty * args.price:,} KRW" if args.price else ""
    )

    console.print(Panel(summary.strip(), title="[bold yellow]Order Summary[/]", border_style="yellow"))

    # ── Mandatory confirmation ─────────────────────────────────────────────────
    answer = console.input("\n[bold red]Confirm order? Type YES to proceed:[/] ").strip()
    if answer != "YES":
        console.print("[yellow]Order cancelled.[/]")
        sys.exit(0)

    try:
        result = kis.place_order(code=code, side=args.side, qty=args.qty, price=args.price)
        console.print("[bold green]Order submitted:[/]")
        console.print(result)
    except Exception as e:
        console.print(f"[bold red]Order failed:[/] {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

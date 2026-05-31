# invest-framework

Semi-automated investment framework for the Korean stock market, built on the
[invest-skills](https://github.com/FinanceData/invest-skills) CLI tools.

## Architecture

```
invest-framework/
├── framework/
│   ├── data/          ← CLI wrappers: FDRClient, DARTClient, KISClient
│   ├── analysis/      ← TechnicalAnalyzer, FundamentalAnalyzer, Screener
│   ├── strategy/      ← Strategy base class + MomentumStrategy, ValueStrategy
│   ├── portfolio/     ← Portfolio tracker + RiskManager
│   ├── signals/       ← SignalGenerator (screener → strategy → display)
│   └── cli/           ← Entry points: screen, analyze, signals, order
└── examples/          ← Runnable demos
```

## Prerequisites

### 1. Install `uv` (if not already installed)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Install the invest-skills CLI tools via `uv`

```bash
uv tool install finance-datareader   # → fdr command
uv tool install opendartreader       # → dart command
uv tool install kis_utils            # → kis_utils command
```

Verify each is on your PATH:

```bash
fdr --help
dart --help
kis_utils --help
```

### 3. Configure API credentials

Copy `.env.example` to `~/.env` and fill in your KIS and DART API keys:

```bash
cp .env.example ~/.env
# then edit ~/.env with your actual keys
```

KIS and DART keys are only needed for account/trading features. Public market
data (price history, listings) works without any credentials.

## Install

```bash
cd ~/Workspaces/invest-framework
uv sync
```

## Usage

### Screen the market

```bash
# Momentum candidates in KOSPI (top 100 stocks)
uv run screen --strategy momentum --market KOSPI --max 100

# Value candidates in KOSDAQ
uv run screen --strategy value --market KOSDAQ
```

### Generate signals

```bash
# Signals from momentum strategy over KOSPI top-50
uv run signals --strategy momentum --market KOSPI --max 50

# Evaluate specific stocks only
uv run signals --codes 005930 000660 035420
```

### Analyze a single stock

```bash
# Full technical + fundamental + DART report for Samsung Electronics
uv run analyze 005930
```

### Place an order (requires manual confirmation)

```bash
# Market buy: 5 shares of 005930
uv run order 005930 buy --qty 5 --price 0

# Limit sell: 10 shares at 280,000 KRW
uv run order 005930 sell --qty 10 --price 280000
```

## Workflow

```
screen → signals → analyze → (human reviews) → order
```

1. **screen** — narrows the universe by quick technical filters
2. **signals** — runs the full strategy and generates ranked BUY/SELL signals
3. **analyze** — deep-dive: technicals + financials + DART disclosures
4. **Human decision** — you review the signal and decide
5. **order** — submits via KIS only after you type `YES`

## Strategies

| Strategy  | Logic                                     | Key params                          |
|-----------|-------------------------------------------|-------------------------------------|
| momentum  | High ROC, above MA20/MA60, RSI 40-70, MACD+ | `--min_roc`, `--rsi_min/max`     |
| value     | Low PER/PBR, high ROE, price above MA60   | `--max_per`, `--max_pbr`, `--min_roe` |

## Extending

Add a new strategy by subclassing `framework.strategy.base.Strategy`:

```python
from framework.strategy.base import Strategy, Signal, SignalType
import pandas as pd

class MyStrategy(Strategy):
    name = "my_strategy"

    def evaluate(self, code: str, name: str, price_df: pd.DataFrame) -> Signal | None:
        # your logic here
        ...
```

Register it in `framework/cli/signals.py` and `screen.py`.

# Usage Guide

A complete reference for the invest-framework — a semi-automated investment framework for the Korean stock market.

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [How It Works](#how-it-works)
3. [Commands](#commands)
   - [screen](#1-screen)
   - [signals](#2-signals)
   - [analyze](#3-analyze)
   - [order](#4-order)
4. [Strategies](#strategies)
   - [momentum](#momentum-strategy)
   - [value](#value-strategy)
5. [Market Options](#market-options)
6. [Understanding the Output](#understanding-the-output)
   - [Technical Indicators](#technical-indicators)
   - [Signal Table](#signal-table)
   - [Analyze Report](#analyze-report)
7. [Daily Workflow](#daily-workflow)
8. [Adding a Custom Strategy](#adding-a-custom-strategy)

---

## Quick Start

```bash
cd ~/Workspaces/invest-framework

# See what's trending in KOSPI today
uv run signals --strategy momentum --market KOSPI --max 50

# Deep-dive a specific stock (Samsung Electronics)
uv run analyze 005930

# Place a buy order (will ask you to confirm)
uv run order 005930 buy --qty 5 --price 0
```

---

## How It Works

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│  screen  │ →  │ signals  │ →  │ analyze  │ →  │  order   │
└──────────┘    └──────────┘    └──────────┘    └──────────┘
 Wide filter     Ranked BUY/     Deep dive one    Place trade
 on a market     SELL signals    stock            (manual YES)
```

The framework **never trades automatically**. Every order requires you to type `YES` before anything is sent to the exchange.

---

## Commands

All commands are run from inside `~/Workspaces/invest-framework` with `uv run`.

---

### 1. `screen`

Scans an entire market and returns stocks that match a strategy's basic filter. Use this to quickly see "what looks interesting today."

```bash
uv run screen [options]
```

#### Options

| Option | Values | Default | Description |
|--------|--------|---------|-------------|
| `--strategy` | `momentum`, `value` | `momentum` | Which rule set to filter by |
| `--market` | `KOSPI`, `KOSDAQ`, `KRX` | `KOSPI` | Which exchange to scan |
| `--max` | any number | `100` | How many stocks to scan (higher = slower) |
| `--start` | year e.g. `2024` | `2024` | How far back to pull price history |

#### Examples

```bash
# Momentum candidates in KOSPI, scanning 150 stocks
uv run screen --strategy momentum --market KOSPI --max 150

# Value candidates in KOSDAQ
uv run screen --strategy value --market KOSDAQ --max 100

# Wider scan across all KRX stocks (slow, ~5 min)
uv run screen --strategy momentum --market KRX --max 500
```

#### Output

A ranked table sorted by recent momentum (ROC20 ↓):

```
code    name        price     roc20   rsi14   macd_hist   ma20
──────────────────────────────────────────────────────────────
000660  SK하이닉스  187,500   12.3%   61.2    245.1       175,200
005930  삼성전자     79,400    8.7%   55.8    180.4        74,100
...
```

---

### 2. `signals`

Runs the **full strategy evaluation** on a market or a specific list of stock codes. Outputs a BUY / SELL / WATCH table with confidence scores and exact reasons.

```bash
uv run signals [options]
```

#### Options

| Option | Values | Default | Description |
|--------|--------|---------|-------------|
| `--strategy` | `momentum`, `value` | `momentum` | Strategy to apply |
| `--market` | `KOSPI`, `KOSDAQ`, `KRX` | `KOSPI` | Universe to scan |
| `--max` | any number | `50` | Universe size to scan |
| `--start` | year | `2024` | Price history depth |
| `--codes` | list of codes | (none) | Skip the scan and evaluate only these codes |

#### Examples

```bash
# Full scan: top 50 KOSPI stocks with momentum strategy
uv run signals --strategy momentum --market KOSPI --max 50

# Check specific stocks only (much faster — skips the screener)
uv run signals --codes 005930 000660 035420 035720

# Value signals from KOSDAQ
uv run signals --strategy value --market KOSDAQ --max 80

# Look back further for more history
uv run signals --strategy momentum --start 2023 --max 50
```

> **Tip:** `--codes` is the fastest way to evaluate a watchlist. It bypasses scanning hundreds of stocks.

---

### 3. `analyze`

Full deep-dive of a single stock: technical indicators, fundamental ratios (PER/PBR/ROE), and the most recent DART (official exchange) filings.

```bash
uv run analyze <code> [options]
```

#### Arguments & Options

| Argument | Values | Default | Description |
|----------|--------|---------|-------------|
| `code` *(required)* | 6-digit code | — | Stock to analyze, e.g. `005930` |
| `--start` | year | last year | Price history start date |
| `--year` | year | last year | Fiscal year for financial statements |

#### Examples

```bash
# Analyze Samsung Electronics with defaults
uv run analyze 005930

# Analyze SK Hynix with 2 years of history
uv run analyze 000660 --start 2023

# Analyze Kakao and pull 2024 financial statements
uv run analyze 035720 --year 2024
```

#### Common Stock Codes

| Code | Company |
|------|---------|
| `005930` | 삼성전자 (Samsung Electronics) |
| `000660` | SK하이닉스 (SK Hynix) |
| `035420` | NAVER |
| `035720` | 카카오 (Kakao) |
| `005380` | 현대자동차 (Hyundai Motor) |
| `051910` | LG화학 (LG Chem) |
| `006400` | 삼성SDI (Samsung SDI) |
| `003550` | LG (LG Corp) |

---

### 4. `order`

Places a buy or sell order through the KIS (Korea Investment & Securities) API. **Always shows a confirmation prompt before sending anything.**

```bash
uv run order <code> <side> --qty <number> [--price <KRW>]
```

#### Arguments & Options

| Argument | Values | Default | Description |
|----------|--------|---------|-------------|
| `code` *(required)* | 6-digit code | — | Stock to trade |
| `side` *(required)* | `buy`, `sell` | — | Direction |
| `--qty` *(required)* | number | — | How many shares |
| `--price` | KRW amount or `0` | `0` | `0` = market order. A number = limit order |

#### Market Order vs Limit Order

| Type | `--price` | What happens |
|------|-----------|-------------|
| **Market order** | `0` | Fills immediately at the current market price |
| **Limit order** | e.g. `75000` | Only fills if the price reaches your number; may not fill at all |

#### Examples

```bash
# Market buy 5 shares of Samsung (fills immediately at market price)
uv run order 005930 buy --qty 5 --price 0

# Limit buy 10 shares of SK Hynix — only if price drops to 175,000 KRW
uv run order 000660 buy --qty 10 --price 175000

# Market sell 3 shares of NAVER
uv run order 035420 sell --qty 3 --price 0

# Limit sell 5 shares of Samsung at 85,000 KRW (take profit)
uv run order 005930 sell --qty 5 --price 85000
```

> ⚠️ **Requires KIS API credentials** in `~/.env`. See `.env.example` for setup.  
> ⚠️ The command shows the order summary and asks you to type `YES` before sending.

---

## Strategies

### Momentum Strategy

**Philosophy:** Buy stocks that are already trending up with accelerating momentum, but before they become overbought.

**Best for:** Active trading, trending markets, shorter holding periods (days to weeks).

#### Buy conditions (needs 3 of 5)

| Condition | Default | Meaning |
|-----------|---------|---------|
| ROC20 > 5% | 5% | Gained more than 5% in the last 20 days |
| Price > MA20 | — | Trading above its 1-month average (short uptrend) |
| Price > MA60 | — | Trading above its 3-month average (long uptrend) |
| RSI between 40–70 | 40 / 70 | Strong momentum but not overbought yet |
| MACD histogram > 0 | — | Momentum is accelerating |

#### Sell conditions (needs 2 of 3)

| Condition | Meaning |
|-----------|---------|
| Price < MA20 | Short-term uptrend broken |
| RSI > 75 | Overbought — likely to pull back |
| MACD histogram < 0 | Momentum turning negative |

---

### Value Strategy

**Philosophy:** Buy high-quality companies trading cheaply relative to their earnings and assets.

**Best for:** Longer-term holding (weeks to months), fundamentals-driven investors.

#### Buy conditions (needs 3 of 4)

| Condition | Default | Meaning |
|-----------|---------|---------|
| PER < 12 | 12× | Paying less than 12 years of earnings |
| PBR < 1.2 | 1.2× | Price near or below asset value |
| ROE > 8% | 8% | The company is efficiently profitable |
| Price > MA60 | — | Not in a downtrend |

#### Sell conditions

| Condition | Meaning |
|-----------|---------|
| RSI > 70 | Overbought — mean-reversion likely |
| Price > 2× MA60 | Way above its long-term average — target reached |

---

## Market Options

| Market | What it contains | Size | Speed |
|--------|-----------------|------|-------|
| `KOSPI` | Large/blue-chip companies (Samsung, Hyundai, LG…) | ~800 stocks | Fast |
| `KOSDAQ` | Tech, biotech, small/growth companies | ~1,600 stocks | Medium |
| `KRX` | Everything (KOSPI + KOSDAQ combined) | ~2,400 stocks | Slow |

**Recommendation:** Start with `KOSPI` for fewer, more liquid companies. Use `KOSDAQ` for growth plays. Use `--max` to control how many are scanned.

---

## Understanding the Output

### Technical Indicators

These are all calculated from the stock's **daily closing price history**.

| Indicator | Range | Green zone | Red zone | What it tells you |
|-----------|-------|-----------|----------|-------------------|
| **MA5** | price | price > MA5 | price < MA5 | 1-week trend |
| **MA20** | price | price > MA20 | price < MA20 | 1-month trend |
| **MA60** | price | price > MA60 | price < MA60 | 3-month trend |
| **RSI(14)** | 0–100 | 40–70 | < 30 or > 70 | Momentum speed; oversold/overbought |
| **MACD Histogram** | +/− | > 0 | < 0 | Is momentum accelerating or fading? |
| **BB %B** | 0–100% | 20–80 | < 20 or > 80 | Where in the volatility band the price sits |
| **ROC(20)** | % | > 0 | < 0 | Raw % price change over 20 days |
| **Volume Ratio** | ratio | > 1.5 | < 0.5 | Is trading activity unusually high or low? |

### Signal Table

```
BUY Signals
──────────────────────────────────────────────────────────────────────────────
 Code    Name          Price    Conf    Reasons
──────────────────────────────────────────────────────────────────────────────
 000660  SK하이닉스    187,500   80%    ROC20=12.3% > 5%
                                        Price above MA20 (175,200)
                                        Price above MA60 (162,400)
                                        RSI=61 in range [40-70]
```

| Field | Meaning |
|-------|---------|
| **Signal** | BUY / SELL / WATCH |
| **Price** | Last closing price in KRW |
| **Conf** | What % of the strategy's conditions were met. **Not** a probability of profit |
| **Reasons** | Exactly which conditions fired |

**WATCH** means the stock is on the radar — some conditions pass but not enough for a full signal yet.

### Analyze Report

`analyze` produces three sections:

#### Section 1: Technical Indicators
All the indicators from the table above for that single stock.

#### Section 2: Fundamental Snapshot

| Metric | Good sign | Bad sign |
|--------|-----------|----------|
| **PER** (Price/Earnings) | Under 12–15 | Over 30 |
| **PBR** (Price/Book) | Under 1.5 | Over 3 |
| **ROE** (Return on Equity) | Over 10% | Under 5% |
| **Debt Ratio** | Under 100% | Over 200% |
| **Operating Margin** | Over 10% | Under 3% |

#### Section 3: DART Filings
Recent official filings from Korea's disclosure system (like the US SEC). Flags things like earnings reports, dividend announcements, new share issuances, or management changes.

---

## Daily Workflow

### Option A: Full market scan (10–15 min)

```bash
# 1. Screen for candidates
uv run screen --strategy momentum --market KOSPI --max 150

# 2. Get ranked signals from same universe
uv run signals --strategy momentum --market KOSPI --max 150

# 3. Deep-dive the top BUY signals
uv run analyze 000660
uv run analyze 005930

# 4. Place an order if you decide to act
uv run order 000660 buy --qty 10 --price 0
```

### Option B: Watchlist check (1–2 min)

```bash
# Check only your specific watchlist stocks
uv run signals --codes 005930 000660 035420 005380 051910

# Deep-dive whichever triggered
uv run analyze 035420
```

---

## Adding a Custom Strategy

Create a new file in `framework/strategy/`:

```python
# framework/strategy/my_strategy.py
from framework.strategy.base import Strategy, Signal, SignalType
import pandas as pd

class MyStrategy(Strategy):
    name = "my_strategy"

    def evaluate(self, code: str, name: str, price_df: pd.DataFrame) -> Signal | None:
        from framework.analysis.technicals import TechnicalAnalyzer
        ta = TechnicalAnalyzer(price_df)
        s = ta.summary()

        # Example: buy when RSI is oversold and recovering
        if s["rsi14"] < 35 and s["macd_hist"] > 0:
            return Signal(
                code=code, name=name,
                signal=SignalType.BUY,
                price=s["price"],
                reasons=[f"RSI oversold ({s['rsi14']:.0f}) + MACD turning up"],
                confidence=0.7,
                strategy=self.name,
            )
        return None

    def screener_filter(self, tech_summary: dict) -> bool:
        # Quick pre-filter (runs before full evaluate, much faster)
        return tech_summary.get("rsi14", 100) < 40
```

Then register it in both `framework/cli/signals.py` and `framework/cli/screen.py`:

```python
# In the STRATEGIES dict at the top of each file:
from framework.strategy.my_strategy import MyStrategy
STRATEGIES = {"momentum": MomentumStrategy, "value": ValueStrategy, "my_strategy": MyStrategy}
```

Use it:

```bash
uv run signals --strategy my_strategy --market KOSPI
```

"""Portfolio page — holdings, P&L, and risk alerts."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
from webapp.components.styles import inject

st.set_page_config(page_title="Portfolio · Invest", page_icon="💼", layout="wide", initial_sidebar_state="expanded")
inject()

st.markdown('<p class="page-title">💼 Portfolio</p>', unsafe_allow_html=True)
st.markdown('<p class="page-subtitle">Track your holdings, P&amp;L, and risk alerts</p>', unsafe_allow_html=True)

PORTFOLIO_FILE = Path(__file__).parent.parent.parent / "portfolio.json"

from framework.portfolio.manager import Portfolio
from framework.portfolio.risk import RiskManager

portfolio = Portfolio(str(PORTFOLIO_FILE))
risk = RiskManager(portfolio)

# ── Sidebar: add position manually ───────────────────────────────────────────
with st.sidebar:
    st.markdown("### ➕ Add Position")
    p_code  = st.text_input("Code", placeholder="005930")
    p_name  = st.text_input("Name", placeholder="삼성전자")
    p_qty   = st.number_input("Qty", min_value=1, value=1)
    p_price = st.number_input("Avg Price (₩)", min_value=1, value=70000)
    if st.button("Add", use_container_width=True):
        if p_code and p_name:
            portfolio.add_position(p_code.zfill(6), p_name, int(p_qty), float(p_price))
            st.success(f"Added {p_name}")
            st.rerun()

    st.markdown("---")
    st.markdown("### 💰 Set Cash")
    cash_val = st.number_input("Cash (₩)", min_value=0, value=int(portfolio.cash), step=100000)
    if st.button("Update Cash", use_container_width=True):
        portfolio.set_cash(cash_val)
        st.success("Cash updated")
        st.rerun()

# ── Fetch current prices via KIS (best-effort) ────────────────────────────────
@st.cache_data(ttl=60, show_spinner=False)
def fetch_prices(codes: tuple) -> dict:
    try:
        from framework.data import KISClient
        kis = KISClient()
        result = {}
        for c in codes:
            try:
                q = kis.current_price(c)
                result[c] = float(q.get("stck_prpr") or q.get("output", {}).get("stck_prpr", 0))
            except Exception:
                pass
        return result
    except Exception:
        return {}

# Fallback: use FDR for prices if KIS not configured
@st.cache_data(ttl=300, show_spinner=False)
def fetch_prices_fdr(codes: tuple) -> dict:
    from framework.data import FDRClient
    from datetime import date
    fdr = FDRClient()
    result = {}
    for c in codes:
        try:
            df = fdr.price(c, start=str(date.today().year))
            df.columns = [col.title() for col in df.columns]
            if not df.empty:
                result[c] = float(df["Close"].iloc[-1])
        except Exception:
            pass
    return result

positions = portfolio.positions
codes_tuple = tuple(positions.keys())

prices = {}
if codes_tuple:
    with st.spinner("Fetching current prices…"):
        prices = fetch_prices(codes_tuple)
        # Fill missing via FDR
        missing = tuple(c for c in codes_tuple if c not in prices)
        if missing:
            fdr_prices = fetch_prices_fdr(missing)
            prices.update(fdr_prices)

# ── Summary metrics ───────────────────────────────────────────────────────────
total_book    = portfolio.total_book_value()
total_market  = sum(positions[c].qty * prices.get(c, positions[c].avg_price)
                    for c in positions)
total_pnl     = total_market - total_book
cash          = portfolio.cash
total_assets  = total_market + cash
pnl_pct       = (total_pnl / total_book * 100) if total_book > 0 else 0.0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Assets",    f"₩{total_assets:,.0f}")
c2.metric("Holdings Value",  f"₩{total_market:,.0f}",
          delta=f"₩{total_pnl:+,.0f} ({pnl_pct:+.1f}%)")
c3.metric("Cash",            f"₩{cash:,.0f}")
c4.metric("Positions",       len(positions))

st.markdown("<hr>", unsafe_allow_html=True)

# ── Risk alerts ───────────────────────────────────────────────────────────────
alerts = risk.check_stop_loss(prices) if prices else []
if alerts:
    st.markdown('<p class="section-header" style="color:#FF3B30">⚠️ Risk Alerts</p>',
                unsafe_allow_html=True)
    for a in alerts:
        color = "#FF3B30" if a["action"] == "STOP_LOSS" else "#34C759"
        label = "🔴 STOP LOSS" if a["action"] == "STOP_LOSS" else "🟢 TAKE PROFIT"
        st.markdown(f"""
        <div class="signal-card" style="border-left:4px solid {color}">
            <div style="display:flex;justify-content:space-between;align-items:center">
                <div>
                    <div class="code">{a['code']}</div>
                    <div class="name">{a['name']}</div>
                </div>
                <div style="text-align:right">
                    <span style="background:{color};color:#fff;border-radius:980px;
                                 padding:0.3rem 0.9rem;font-size:0.82rem;font-weight:600">
                        {label}
                    </span>
                    <div style="font-size:1.1rem;font-weight:700;color:{color};margin-top:0.3rem">
                        {a['pnl_pct']:+.1f}%
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)

# ── Holdings table ────────────────────────────────────────────────────────────
st.markdown('<p class="section-header">Holdings</p>', unsafe_allow_html=True)

if not positions:
    st.markdown("""
    <div style="background:#FFFFFF;border-radius:16px;padding:2.5rem;text-align:center;
                box-shadow:0 2px 8px rgba(0,0,0,0.06)">
        <div style="font-size:2.5rem">💼</div>
        <div style="font-size:1rem;color:#1D1D1F;font-weight:500;margin-top:0.5rem">
            No positions yet
        </div>
        <div style="font-size:0.85rem;color:#86868B;margin-top:0.3rem">
            Add positions using the sidebar
        </div>
    </div>
    """, unsafe_allow_html=True)
else:
    for code, pos in positions.items():
        cur     = prices.get(code, pos.avg_price)
        pnl     = pos.pnl(cur)
        pnl_p   = pos.pnl_pct(cur)
        color   = "#34C759" if pnl >= 0 else "#FF3B30"
        sign    = "+" if pnl >= 0 else ""
        weight  = (pos.qty * cur / total_market * 100) if total_market > 0 else 0

        st.markdown(f"""
        <div class="signal-card">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem">
                <div style="flex:2;min-width:120px">
                    <div class="code">{code}</div>
                    <div class="name">{pos.name}</div>
                    <div style="font-size:0.8rem;color:#86868B;margin-top:0.2rem">
                        {pos.qty} shares · avg ₩{pos.avg_price:,.0f} · since {pos.entry_date}
                    </div>
                </div>
                <div style="text-align:right">
                    <div style="font-size:1.1rem;font-weight:600;color:#1D1D1F">
                        ₩{cur:,.0f}
                    </div>
                    <div style="font-size:0.95rem;font-weight:600;color:{color}">
                        {sign}{pnl_p:.1f}%  ({sign}₩{abs(pnl):,.0f})
                    </div>
                    <div style="font-size:0.78rem;color:#86868B;margin-top:0.2rem">
                        {weight:.1f}% of portfolio
                    </div>
                </div>
            </div>
            <!-- weight bar -->
            <div class="conf-bar-bg" style="margin-top:0.8rem">
                <div style="background:#007AFF;border-radius:4px;height:6px;width:{min(weight,100):.1f}%"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_rm = st.columns([4, 1])
        with col_rm[1]:
            if st.button(f"Remove {code}", key=f"rm_{code}"):
                portfolio.remove_position(code, pos.qty, cur)
                st.rerun()

# ── Position sizing helper ────────────────────────────────────────────────────
st.markdown("<hr>", unsafe_allow_html=True)
st.markdown('<p class="section-header">Position Sizing Helper</p>', unsafe_allow_html=True)
st.markdown('<p class="section-sub">How many shares can I buy without exceeding the 10% limit?</p>',
            unsafe_allow_html=True)

ps_code  = st.text_input("Stock code", placeholder="005930", key="ps_code")
ps_price = st.number_input("Current price (₩)", min_value=1, value=70000, key="ps_price")
if ps_code:
    qty = risk.suggested_qty(float(ps_price), total_assets)
    amount = qty * ps_price
    st.markdown(f"""
    <div class="fund-card">
        <div style="display:flex;gap:2rem;flex-wrap:wrap">
            <div class="fund-item">
                <div class="fund-label">Suggested Qty</div>
                <div class="fund-value">{qty:,} shares</div>
            </div>
            <div class="fund-item">
                <div class="fund-label">Amount</div>
                <div class="fund-value">₩{amount:,.0f}</div>
            </div>
            <div class="fund-item">
                <div class="fund-label">Max per position</div>
                <div class="fund-value" style="color:#86868B">{risk.max_position_pct*100:.0f}% of assets</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

"""Home page — market overview and quick signal summary."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st

from webapp.components.styles import inject

st.set_page_config(
    page_title="Invest Framework",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<p class="page-title">📈 Invest Framework</p>
<p class="page-subtitle">Semi-automated investment framework for the Korean stock market</p>
""", unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)

# ── Market indices ────────────────────────────────────────────────────────────
st.markdown('<p class="section-header">Market Overview</p>', unsafe_allow_html=True)

INDICES = [
    ("KS11",    "KOSPI"),
    ("KQ11",    "KOSDAQ"),
    ("KS200",   "KOSPI 200"),
    ("USD/KRW", "USD/KRW"),
]

@st.cache_data(ttl=300, show_spinner=False)
def get_index_data():
    from framework.data import FDRClient
    fdr = FDRClient()
    results = {}
    for symbol, label in INDICES:
        try:
            df = fdr.price(symbol, start="2025-01-01")
            df.columns = [c.title() for c in df.columns]
            close = df["Close"].dropna()          # drop NaN rows → fixes nan% bug
            if close.empty:
                results[label] = None
                continue
            latest = float(close.iloc[-1])
            prev   = float(close.iloc[-2]) if len(close) > 1 else latest
            pct    = (latest - prev) / prev * 100 if prev else 0.0
            results[label] = {"value": latest, "pct": pct, "series": close}
        except Exception:
            results[label] = None
    return results

with st.spinner("Loading market data…"):
    indices = get_index_data()

cols = st.columns(len(indices))
for col, (label, data) in zip(cols, indices.items()):
    with col:
        if data is not None:
            st.metric(label=label, value=f"{data['value']:,.2f}",
                      delta=f"{data['pct']:+.2f}%")
        else:
            st.metric(label=label, value="—")

# ── Index trend chart ─────────────────────────────────────────────────────────
valid = {k: v for k, v in indices.items() if v is not None}
if valid:
    sel_col, per_col = st.columns([2, 3])
    with sel_col:
        sel_index = st.selectbox("Index", list(valid.keys()), index=0,
                                 label_visibility="collapsed")
    with per_col:
        period = st.radio("Period", ["1M", "3M", "6M", "1Y"], index=2,
                          horizontal=True, label_visibility="collapsed")
    ndays  = {"1M": 21, "3M": 63, "6M": 126, "1Y": 252}[period]
    series = valid[sel_index]["series"].tail(ndays)
    win_pct = ((series.iloc[-1] - series.iloc[0]) / series.iloc[0] * 100
               if len(series) > 1 else 0.0)
    from webapp.components.charts import index_area_chart
    st.plotly_chart(
        index_area_chart(series, title=f"{sel_index} · {period}  ({win_pct:+.1f}%)",
                         up=win_pct >= 0),
        use_container_width=True,
    )

st.markdown("<hr>", unsafe_allow_html=True)

# ── Quick signal summary ──────────────────────────────────────────────────────
st.markdown('<p class="section-header">Quick Signal Summary</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="section-sub">Run a fast scan on KOSPI top-30 stocks with the momentum strategy</p>',
    unsafe_allow_html=True,
)

if st.button("Run Quick Scan"):
    from framework.analysis.screener import ScreenerConfig
    from framework.signals.generator import SignalGenerator
    from framework.strategy.momentum import MomentumStrategy

    strategy = MomentumStrategy()
    cfg = ScreenerConfig(market="KOSPI", start_year="2025", max_stocks=30)
    gen = SignalGenerator(strategy=strategy, config=cfg)

    with st.spinner("Scanning KOSPI…"):
        signals = gen.run()

    from framework.strategy.base import SignalType

    buy   = [s for s in signals if s.signal == SignalType.BUY]
    sell  = [s for s in signals if s.signal == SignalType.SELL]
    watch = [s for s in signals if s.signal == SignalType.WATCH]

    c1, c2, c3 = st.columns(3)
    c1.metric("🟢 BUY",   len(buy))
    c2.metric("🔴 SELL",  len(sell))
    c3.metric("🟡 WATCH", len(watch))

    if signals:
        st.markdown("<br>**Top signals:**", unsafe_allow_html=True)
        for s in signals[:5]:
            color = {"BUY": "#34C759", "SELL": "#FF3B30", "WATCH": "#FF9F0A"}[s.signal.value]
            reasons_html = "".join(
                f'<span class="reason-tag">{r}</span>' for r in s.reasons
            )
            pct = int(s.confidence * 100)
            bar_cls = {"BUY": "buy", "SELL": "sell", "WATCH": "watch"}[s.signal.value]
            st.markdown(f"""
            <div class="signal-card">
                <div style="display:flex; justify-content:space-between; align-items:center">
                    <div>
                        <div class="code">{s.code}</div>
                        <div class="name">{s.name}</div>
                        <div class="price">₩{s.price:,.0f}</div>
                        <div style="margin-top:0.5rem">{reasons_html}</div>
                    </div>
                    <div style="text-align:right; min-width:80px">
                        <span style="background:{color};color:#fff;border-radius:980px;
                                     padding:0.25rem 0.8rem;font-size:0.8rem;font-weight:600">
                            {s.signal.value}
                        </span>
                        <div style="margin-top:0.5rem;font-size:0.8rem;color:#86868B">{pct}% conf</div>
                        <div class="conf-bar-bg">
                            <div class="conf-bar-fill-{bar_cls}" style="width:{pct}%"></div>
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.caption("👉 Go to **Signals** for a full scan, or **Analyze** for a stock deep-dive.")

else:
    st.markdown("""
    <div style="background:#FFFFFF;border-radius:16px;padding:2.5rem;text-align:center;
                box-shadow:0 2px 8px rgba(0,0,0,0.06);">
        <div style="font-size:2.5rem;margin-bottom:0.5rem">🔍</div>
        <div style="font-size:1rem;color:#1D1D1F;font-weight:500">Click <strong>Run Quick Scan</strong> to see today's top signals</div>
        <div style="font-size:0.85rem;color:#86868B;margin-top:0.3rem">Scans KOSPI top-30 in ~60 seconds</div>
    </div>
    """, unsafe_allow_html=True)

# ── Navigation hint ───────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("""
<div style="display:flex;gap:1rem;flex-wrap:wrap;">
    <div style="flex:1;min-width:160px;background:#FFFFFF;border-radius:16px;padding:1.2rem;
                box-shadow:0 2px 8px rgba(0,0,0,0.06);text-align:center">
        <div style="font-size:1.5rem">📊</div>
        <div style="font-weight:600;margin:0.3rem 0;color:#1D1D1F">Signals</div>
        <div style="font-size:0.82rem;color:#86868B">BUY / SELL / WATCH ranked list</div>
    </div>
    <div style="flex:1;min-width:160px;background:#FFFFFF;border-radius:16px;padding:1.2rem;
                box-shadow:0 2px 8px rgba(0,0,0,0.06);text-align:center">
        <div style="font-size:1.5rem">🔬</div>
        <div style="font-weight:600;margin:0.3rem 0;color:#1D1D1F">Analyze</div>
        <div style="font-size:0.82rem;color:#86868B">Deep-dive charts + fundamentals</div>
    </div>
    <div style="flex:1;min-width:160px;background:#FFFFFF;border-radius:16px;padding:1.2rem;
                box-shadow:0 2px 8px rgba(0,0,0,0.06);text-align:center">
        <div style="font-size:1.5rem">🔎</div>
        <div style="font-weight:600;margin:0.3rem 0;color:#1D1D1F">Screener</div>
        <div style="font-size:0.82rem;color:#86868B">Filter the whole market</div>
    </div>
    <div style="flex:1;min-width:160px;background:#FFFFFF;border-radius:16px;padding:1.2rem;
                box-shadow:0 2px 8px rgba(0,0,0,0.06);text-align:center">
        <div style="font-size:1.5rem">💼</div>
        <div style="font-weight:600;margin:0.3rem 0;color:#1D1D1F">Portfolio</div>
        <div style="font-size:0.82rem;color:#86868B">Holdings &amp; P&amp;L tracker</div>
    </div>
</div>
""", unsafe_allow_html=True)

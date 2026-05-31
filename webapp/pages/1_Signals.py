"""Signals page — full BUY / SELL / WATCH dashboard."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st

from webapp.components.styles import inject

st.set_page_config(page_title="Signals · Invest", page_icon="📊", layout="wide", initial_sidebar_state="expanded")
inject()

st.markdown('<p class="page-title">📊 Signals</p>', unsafe_allow_html=True)
st.markdown('<p class="page-subtitle">Ranked BUY · SELL · WATCH for your chosen strategy and market</p>', unsafe_allow_html=True)

# ── Sidebar controls ──────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    strategy_name = st.selectbox("Strategy", ["momentum", "value"], index=0)
    market        = st.selectbox("Market",   ["KOSPI", "KOSDAQ", "KRX"], index=0)
    max_stocks    = st.slider("Universe size", 10, 200, 50, step=10)
    start_year    = st.selectbox("Price history from", ["2025", "2024", "2023"], index=0)
    st.markdown("---")
    custom_codes  = st.text_input("Or evaluate specific codes",
                                  placeholder="005930 000660 035420",
                                  help="Space or comma-separated. Skips the screener.")
    run = st.button("▶  Run Signals", use_container_width=True)

# ── Run ───────────────────────────────────────────────────────────────────────
if run:
    from framework.analysis.screener import ScreenerConfig
    from framework.signals.generator import SignalGenerator
    from framework.strategy.base import SignalType
    from framework.strategy.momentum import MomentumStrategy
    from framework.strategy.value import ValueStrategy

    STRATS = {"momentum": MomentumStrategy, "value": ValueStrategy}
    strategy = STRATS[strategy_name]()
    cfg = ScreenerConfig(market=market, start_year=start_year, max_stocks=max_stocks)
    gen = SignalGenerator(strategy=strategy, config=cfg)

    codes = None
    if custom_codes.strip():
        import re
        codes = re.split(r"[\s,]+", custom_codes.strip())

    with st.spinner(f"Running {strategy_name} strategy on {market}…"):
        signals = gen.run(codes=codes)

    st.session_state["signals"] = signals
    st.session_state["ran"] = True

# ── Display ───────────────────────────────────────────────────────────────────
if st.session_state.get("ran"):
    from framework.strategy.base import SignalType

    signals = st.session_state["signals"]

    if not signals:
        st.info("No signals generated. Try increasing the universe size or changing the strategy.")
    else:
        buy   = [s for s in signals if s.signal == SignalType.BUY]
        sell  = [s for s in signals if s.signal == SignalType.SELL]
        watch = [s for s in signals if s.signal == SignalType.WATCH]

        # Summary row
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total scanned",  len(signals))
        c2.metric("🟢 BUY",         len(buy))
        c3.metric("🔴 SELL",        len(sell))
        c4.metric("🟡 WATCH",       len(watch))

        st.markdown("<hr>", unsafe_allow_html=True)

        def render_group(group, label, color, bar_cls):
            if not group:
                return
            st.markdown(f'<p class="section-header" style="color:{color}">{label}</p>',
                        unsafe_allow_html=True)
            cols = st.columns(min(len(group), 3))
            for i, s in enumerate(group):
                with cols[i % 3]:
                    reasons_html = "".join(
                        f'<span class="reason-tag">{r}</span>' for r in s.reasons
                    )
                    pct = int(s.confidence * 100)
                    st.markdown(f"""
                    <div class="signal-card">
                        <div class="code">{s.code}</div>
                        <div class="name">{s.name}</div>
                        <div class="price">₩{s.price:,.0f}</div>
                        <div style="margin-top:0.5rem">{reasons_html}</div>
                        <div class="conf-bar-bg" style="margin-top:0.8rem">
                            <div class="conf-bar-fill-{bar_cls}" style="width:{pct}%"></div>
                        </div>
                        <div style="font-size:0.75rem;color:#86868B;margin-top:0.3rem">
                            Confidence: {pct}%
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

        render_group(buy,   "🟢 BUY Signals",   "#34C759", "buy")
        render_group(sell,  "🔴 SELL Signals",  "#FF3B30", "sell")
        render_group(watch, "🟡 Watch List",    "#FF9F0A", "watch")

        # Raw table
        with st.expander("📋 Raw data table"):
            import pandas as pd
            rows = [{
                "Signal": s.signal.value,
                "Code": s.code,
                "Name": s.name,
                "Price": s.price,
                "Confidence": f"{int(s.confidence*100)}%",
                "Reasons": " · ".join(s.reasons),
            } for s in signals]
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
else:
    st.markdown("""
    <div style="background:#FFFFFF;border-radius:16px;padding:3rem;text-align:center;
                box-shadow:0 2px 8px rgba(0,0,0,0.06);">
        <div style="font-size:3rem;margin-bottom:0.5rem">📊</div>
        <div style="font-size:1rem;color:#1D1D1F;font-weight:500">
            Configure your strategy in the sidebar, then click <strong>Run Signals</strong>
        </div>
        <div style="font-size:0.85rem;color:#86868B;margin-top:0.4rem">
            Results stay cached until you run again
        </div>
    </div>
    """, unsafe_allow_html=True)

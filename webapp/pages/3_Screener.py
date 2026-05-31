"""Screener page — filter the market with custom criteria."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
from webapp.components.styles import inject

st.set_page_config(page_title="Screener · Invest", page_icon="🔎", layout="wide", initial_sidebar_state="expanded")
inject()

st.markdown('<p class="page-title">🔎 Screener</p>', unsafe_allow_html=True)
st.markdown('<p class="page-subtitle">Filter the market by technical criteria and visualize the universe</p>', unsafe_allow_html=True)

# ── Sidebar filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Filters")
    market      = st.selectbox("Market", ["KOSPI", "KOSDAQ", "KRX"], index=0)
    max_stocks  = st.slider("Universe size", 20, 300, 80, step=20)
    start_year  = st.selectbox("History from", ["2025", "2024", "2023"], index=0)
    st.markdown("---")
    st.markdown("**Technical filters**")
    min_roc     = st.slider("Min ROC(20) %",   -20, 30, 3)
    rsi_min     = st.slider("RSI min",          0, 50, 30)
    rsi_max     = st.slider("RSI max",         50, 100, 75)
    macd_pos    = st.checkbox("MACD histogram > 0 only", value=False)
    above_ma20  = st.checkbox("Price above MA20 only",   value=False)
    st.markdown("---")
    run = st.button("▶  Run Screener", use_container_width=True)

if run:
    from framework.analysis.screener import Screener, ScreenerConfig

    def custom_filter(t: dict) -> bool:
        if t.get("roc20", -999) < min_roc:
            return False
        rsi = t.get("rsi14", 50)
        if not (rsi_min <= rsi <= rsi_max):
            return False
        if macd_pos and t.get("macd_hist", -1) <= 0:
            return False
        if above_ma20 and t.get("price", 0) <= t.get("ma20", 0):
            return False
        return True

    cfg = ScreenerConfig(market=market, start_year=start_year, max_stocks=max_stocks)

    with st.spinner(f"Scanning {market} ({max_stocks} stocks)…"):
        screener = Screener(cfg)
        df = screener.run(strategy_filter=custom_filter)

    st.session_state["screen_df"] = df
    st.session_state["screen_ran"] = True

if st.session_state.get("screen_ran"):
    df = st.session_state["screen_df"]

    if df is None or df.empty:
        st.warning("No stocks matched your filters. Try relaxing the criteria.")
    else:
        # Summary
        c1, c2, c3 = st.columns(3)
        c1.metric("Candidates found",   len(df))
        if "roc20" in df.columns:
            c2.metric("Avg ROC(20)",    f"{df['roc20'].mean():.1f}%")
            c3.metric("Best ROC(20)",   f"{df['roc20'].max():.1f}%")

        st.markdown("<hr>", unsafe_allow_html=True)

        # Scatter chart
        from webapp.components.charts import screener_scatter
        st.plotly_chart(screener_scatter(df), use_container_width=True)

        st.markdown('<p class="section-header">Results</p>', unsafe_allow_html=True)

        # Color-code ROC column
        import pandas as pd

        display_df = df.copy()
        col_order = ["code", "name", "price", "roc20", "rsi14", "macd_hist", "ma20", "bb_pct"]
        display_df = display_df[[c for c in col_order if c in display_df.columns]]
        display_df.columns = [c.upper() for c in display_df.columns]

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "ROC20":    st.column_config.NumberColumn("ROC(20) %", format="%.1f"),
                "RSI14":    st.column_config.NumberColumn("RSI(14)",   format="%.1f"),
                "PRICE":    st.column_config.NumberColumn("Price ₩",   format="%,.0f"),
                "MA20":     st.column_config.NumberColumn("MA20 ₩",    format="%,.0f"),
                "BB_PCT":   st.column_config.NumberColumn("BB %B",     format="%.1f"),
                "MACD_HIST":st.column_config.NumberColumn("MACD Hist", format="%.2f"),
            },
        )

        with st.expander("📋 Export as CSV"):
            st.download_button(
                "⬇ Download CSV",
                data=df.to_csv(index=False).encode(),
                file_name=f"screen_{market}.csv",
                mime="text/csv",
            )
else:
    st.markdown("""
    <div style="background:#FFFFFF;border-radius:16px;padding:3rem;text-align:center;
                box-shadow:0 2px 8px rgba(0,0,0,0.06);margin-top:1rem">
        <div style="font-size:3rem;margin-bottom:0.5rem">🔎</div>
        <div style="font-size:1rem;color:#1D1D1F;font-weight:500">
            Set your filters in the sidebar and click <strong>Run Screener</strong>
        </div>
        <div style="font-size:0.85rem;color:#86868B;margin-top:0.3rem">
            Results include an interactive scatter plot + sortable table
        </div>
    </div>
    """, unsafe_allow_html=True)

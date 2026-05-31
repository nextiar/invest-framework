"""Analyze page — deep-dive a single stock with interactive charts."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st

from webapp.components.styles import inject

st.set_page_config(page_title="Analyze · Invest", page_icon="🔬", layout="wide", initial_sidebar_state="expanded")
inject()

st.markdown('<p class="page-title">🔬 Analyze</p>', unsafe_allow_html=True)
st.markdown('<p class="page-subtitle">Full technical + fundamental + DART disclosure report for any stock</p>', unsafe_allow_html=True)

# ── Search bar ────────────────────────────────────────────────────────────────
col_input, col_btn = st.columns([3, 1])
with col_input:
    code_input = st.text_input("", placeholder="Enter stock code e.g. 005930  (Samsung Electronics)",
                               label_visibility="collapsed")
with col_btn:
    st.markdown("<br>", unsafe_allow_html=True)
    go = st.button("Analyze →", use_container_width=True)

SHORTCUTS = {
    "005930 삼성전자": "005930",
    "000660 SK하이닉스": "000660",
    "035420 NAVER": "035420",
    "035720 Kakao": "035720",
    "005380 현대자동차": "005380",
}
st.caption("Quick picks: " + "  ·  ".join(f"`{k}`" for k in SHORTCUTS))

code = code_input.strip().zfill(6) if code_input.strip() else None

if go and code:
    with st.spinner(f"Loading data for {code}…"):
        try:
            from framework.analysis.fundamentals import FundamentalAnalyzer
            from framework.analysis.technicals import TechnicalAnalyzer
            from framework.data import DARTClient, FDRClient
            from framework.strategy.momentum import MomentumStrategy
            from framework.strategy.value import ValueStrategy
            from webapp.components.charts import (candlestick_chart, macd_chart,
                                                  rsi_chart, volume_chart)

            fdr  = FDRClient()
            dart = DARTClient()

            df = fdr.price(code, start="2024")
            if df.empty:
                st.error(f"No price data found for code {code}.")
                st.stop()

            df.columns = [c.title() for c in df.columns]
            ta = TechnicalAnalyzer(df)
            s  = ta.summary()
            name = code  # fallback; try to resolve below

            # Resolve name from listing
            try:
                listing = fdr.listing("KRX")
                cc = next((c for c in listing.columns if "Code" in c), None)
                nc = next((c for c in listing.columns if "Name" in c), None)
                if cc and nc:
                    match = listing[listing[cc].astype(str).str.zfill(6) == code]
                    if not match.empty:
                        name = match[nc].iloc[0]
            except Exception:
                pass

            # ── Header ─────────────────────────────────────────────────
            price = s["price"]
            ma20  = s["ma20"]
            roc20 = s["roc20"]
            rsi14 = s["rsi14"]
            trend = "↑ Uptrend" if price > ma20 else "↓ Downtrend"
            trend_color = "#34C759" if price > ma20 else "#FF3B30"
            rsi_label = "Overbought" if rsi14 > 70 else ("Oversold" if rsi14 < 30 else "Neutral")
            rsi_color = "#FF3B30" if rsi14 > 70 else ("#34C759" if rsi14 < 30 else "#007AFF")

            st.markdown(f"""
            <div style="background:#FFFFFF;border-radius:16px;padding:1.6rem 2rem;
                        box-shadow:0 2px 8px rgba(0,0,0,0.06);margin-bottom:1.5rem">
                <div style="display:flex;align-items:baseline;gap:1rem;flex-wrap:wrap">
                    <span style="font-size:1.8rem;font-weight:700;color:#1D1D1F">{name}</span>
                    <span style="font-size:1rem;color:#86868B">{code}</span>
                    <span style="background:{trend_color};color:#fff;border-radius:980px;
                                 padding:0.2rem 0.8rem;font-size:0.82rem;font-weight:600">
                        {trend}
                    </span>
                    <span style="background:{rsi_color};color:#fff;border-radius:980px;
                                 padding:0.2rem 0.8rem;font-size:0.82rem;font-weight:600">
                        RSI {rsi14:.0f} · {rsi_label}
                    </span>
                </div>
                <div style="font-size:2.2rem;font-weight:700;color:#1D1D1F;margin-top:0.3rem">
                    ₩{price:,.0f}
                    <span style="font-size:1rem;color:{'#34C759' if roc20>=0 else '#FF3B30'};
                                 font-weight:500;margin-left:0.5rem">
                        {roc20:+.1f}% (20d)
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # ── Charts ─────────────────────────────────────────────────
            st.markdown('<p class="section-header">Price Chart</p>', unsafe_allow_html=True)
            st.plotly_chart(candlestick_chart(df, title=f"{name} · Candlestick + MA"),
                            use_container_width=True)
            st.plotly_chart(volume_chart(df), use_container_width=True)

            col_rsi, col_macd = st.columns(2)
            with col_rsi:
                rsi_series = ta.rsi()
                st.plotly_chart(rsi_chart(rsi_series), use_container_width=True)
            with col_macd:
                macd_df = ta.macd()
                st.plotly_chart(
                    macd_chart(macd_df["MACD"], macd_df["Signal"], macd_df["Histogram"]),
                    use_container_width=True,
                )

            # ── Technical summary ──────────────────────────────────────
            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown('<p class="section-header">Technical Indicators</p>', unsafe_allow_html=True)

            indicators = [
                ("Current Price", f"₩{s['price']:,.0f}", None),
                ("MA5",  f"₩{s['ma5']:,.0f}",  "green" if price > s['ma5'] else "red"),
                ("MA20", f"₩{s['ma20']:,.0f}", "green" if price > s['ma20'] else "red"),
                ("MA60", f"₩{s['ma60']:,.0f}", "green" if price > s['ma60'] else "red"),
                ("RSI(14)", f"{s['rsi14']:.1f}",
                 "red" if s['rsi14'] > 70 else ("green" if s['rsi14'] < 30 else None)),
                ("MACD Histogram", f"{s['macd_hist']:.2f}",
                 "green" if s['macd_hist'] > 0 else "red"),
                ("BB %B", f"{s['bb_pct']:.1f}%",
                 "red" if s['bb_pct'] > 80 else ("green" if s['bb_pct'] < 20 else None)),
                ("ROC(20)", f"{s['roc20']:+.1f}%",
                 "green" if s['roc20'] > 0 else "red"),
            ]

            cols = st.columns(4)
            for i, (lbl, val, color_cls) in enumerate(indicators):
                with cols[i % 4]:
                    color_style = ({"green": "color:#34C759", "red": "color:#FF3B30"}
                                   .get(color_cls, "color:#1D1D1F"))
                    st.markdown(f"""
                    <div class="fund-card" style="margin-bottom:0.75rem">
                        <div class="fund-label">{lbl}</div>
                        <div class="fund-value" style="{color_style}">{val}</div>
                    </div>
                    """, unsafe_allow_html=True)

            # ── Strategy signal ────────────────────────────────────────
            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown('<p class="section-header">Strategy Signals</p>', unsafe_allow_html=True)

            scols = st.columns(2)
            for col, (strat_cls, strat_name) in zip(
                scols, [(MomentumStrategy, "Momentum"), (ValueStrategy, "Value")]
            ):
                with col:
                    sig = strat_cls().evaluate(code, name, df)
                    if sig:
                        color = {"BUY":"#34C759","SELL":"#FF3B30","WATCH":"#FF9F0A","HOLD":"#86868B"
                                 }.get(sig.signal.value, "#86868B")
                        reasons_html = "".join(
                            f'<span class="reason-tag">{r}</span>' for r in sig.reasons
                        )
                        st.markdown(f"""
                        <div class="signal-card">
                            <div style="font-size:0.8rem;color:#86868B;font-weight:500;
                                        text-transform:uppercase;letter-spacing:0.05em">
                                {strat_name} Strategy
                            </div>
                            <div style="margin:0.4rem 0">
                                <span style="background:{color};color:#fff;border-radius:980px;
                                             padding:0.3rem 1rem;font-size:0.9rem;font-weight:600">
                                    {sig.signal.value}
                                </span>
                                <span style="color:#86868B;font-size:0.85rem;margin-left:0.6rem">
                                    {int(sig.confidence*100)}% confidence
                                </span>
                            </div>
                            <div>{reasons_html}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div class="signal-card" style="opacity:0.5">
                            <div style="font-size:0.8rem;color:#86868B;font-weight:500;
                                        text-transform:uppercase">
                                {strat_name} Strategy
                            </div>
                            <div style="margin-top:0.4rem;color:#86868B">No signal</div>
                        </div>
                        """, unsafe_allow_html=True)

            # ── Fundamentals ───────────────────────────────────────────
            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown('<p class="section-header">Fundamentals</p>', unsafe_allow_html=True)

            try:
                finstate = fdr.finstate_annual(code)
                from framework.analysis.fundamentals import FundamentalAnalyzer
                fa = FundamentalAnalyzer(finstate=finstate)
                fund = fa.summary(price)

                FUND_META = {
                    "per":             ("PER",              "× earnings",  lambda v: "red" if v > 25 else ("green" if v < 12 else None)),
                    "pbr":             ("PBR",              "× book",      lambda v: "red" if v > 3  else ("green" if v < 1.2 else None)),
                    "roe":             ("ROE",              "%",           lambda v: "green" if v > 10 else ("red" if v < 5 else None)),
                    "debt_ratio":      ("Debt Ratio",       "%",           lambda v: "red" if v > 200 else ("green" if v < 80 else None)),
                    "operating_margin":("Op. Margin",       "%",           lambda v: "green" if v > 10 else ("red" if v < 3 else None)),
                }
                fcols = st.columns(len(FUND_META))
                for col, (key, (label, unit, color_fn)) in zip(fcols, FUND_META.items()):
                    val = fund.get(key)
                    with col:
                        if val is not None:
                            color_cls = color_fn(val)
                            color_style = ({"green": "color:#34C759", "red": "color:#FF3B30"}
                                           .get(color_cls, "color:#1D1D1F"))
                            st.markdown(f"""
                            <div class="fund-card">
                                <div class="fund-label">{label}</div>
                                <div class="fund-value" style="{color_style}">{val:.1f}<span style="font-size:0.7rem;color:#86868B"> {unit}</span></div>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown(f"""
                            <div class="fund-card" style="opacity:0.4">
                                <div class="fund-label">{label}</div>
                                <div class="fund-value" style="color:#86868B">N/A</div>
                            </div>
                            """, unsafe_allow_html=True)
            except Exception as e:
                st.warning(f"Fundamentals unavailable: {e}")

            # ── DART filings ───────────────────────────────────────────
            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown('<p class="section-header">Recent DART Filings</p>', unsafe_allow_html=True)
            try:
                from datetime import date
                year = date.today().year
                disclosures = dart.disclosures(code, start=f"{year-1}-01-01")
                if disclosures:
                    import pandas as pd
                    rows = [{"Date": d.get("rcept_dt",""), "Filing": d.get("report_nm","")}
                            for d in disclosures[:10]]
                    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
                else:
                    st.info("No recent DART filings found. (API key may be needed.)")
            except Exception:
                st.info("DART filings require a DART API key in ~/.env.")

        except Exception as e:
            st.error(f"Error loading data: {e}")

elif go and not code:
    st.warning("Please enter a stock code.")
else:
    st.markdown("""
    <div style="background:#FFFFFF;border-radius:16px;padding:3rem;text-align:center;
                box-shadow:0 2px 8px rgba(0,0,0,0.06);margin-top:1rem">
        <div style="font-size:3rem;margin-bottom:0.5rem">🔬</div>
        <div style="font-size:1rem;color:#1D1D1F;font-weight:500">
            Enter a stock code above to see the full analysis
        </div>
        <div style="font-size:0.85rem;color:#86868B;margin-top:0.3rem">
            Try <strong>005930</strong> (Samsung) or <strong>000660</strong> (SK Hynix)
        </div>
    </div>
    """, unsafe_allow_html=True)

"""Apple-style CSS injected into every Streamlit page."""
import streamlit as st

APPLE_CSS = """
<style>
/* ── Base ─────────────────────────────────────────── */
html, body, [class*="css"] {
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display",
                 "SF Pro Text", "Helvetica Neue", Arial, sans-serif;
}
.stApp {
    background-color: #F5F5F7;
}

/* ── Hide Streamlit chrome ─────────────────────────── */
#MainMenu, footer, header { visibility: hidden; }
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

/* ── Sidebar ───────────────────────────────────────── */
[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E5E5EA;
}
[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem;
}

/* ── Metric cards ──────────────────────────────────── */
[data-testid="metric-container"] {
    background: #FFFFFF;
    border-radius: 16px;
    padding: 1.2rem 1.4rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    border: none;
}
[data-testid="metric-container"] label {
    color: #86868B;
    font-size: 0.78rem;
    font-weight: 500;
    letter-spacing: 0.02em;
    text-transform: uppercase;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #1D1D1F;
    font-size: 1.6rem;
    font-weight: 600;
}

/* ── Buttons ───────────────────────────────────────── */
.stButton > button {
    background: #007AFF;
    color: #FFFFFF;
    border: none;
    border-radius: 980px;
    padding: 0.55rem 1.6rem;
    font-size: 0.9rem;
    font-weight: 500;
    cursor: pointer;
    transition: background 0.2s ease, transform 0.1s ease;
}
.stButton > button:hover {
    background: #0066DC;
    transform: translateY(-1px);
}
.stButton > button:active {
    transform: translateY(0);
}

/* ── Select / input ────────────────────────────────── */
[data-testid="stSelectbox"] > div > div,
[data-testid="stTextInput"] > div > div > input {
    border-radius: 10px;
    border: 1px solid #D2D2D7;
    background: #FFFFFF;
}

/* ── Dataframe / table ─────────────────────────────── */
[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

/* ── Divider ───────────────────────────────────────── */
hr {
    border: none;
    border-top: 1px solid #E5E5EA;
    margin: 1.5rem 0;
}

/* ── Signal cards ──────────────────────────────────── */
.signal-card {
    background: #FFFFFF;
    border-radius: 16px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 0.75rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    transition: box-shadow 0.2s ease, transform 0.15s ease;
}
.signal-card:hover {
    box-shadow: 0 4px 16px rgba(0,0,0,0.10);
    transform: translateY(-2px);
}
.signal-card .code {
    font-size: 0.78rem;
    color: #86868B;
    font-weight: 500;
    letter-spacing: 0.05em;
}
.signal-card .name {
    font-size: 1.15rem;
    font-weight: 600;
    color: #1D1D1F;
    margin: 0.1rem 0 0.4rem;
}
.signal-card .price {
    font-size: 1rem;
    color: #1D1D1F;
    font-weight: 500;
}
.signal-card .reason-tag {
    display: inline-block;
    background: #F2F2F7;
    color: #3A3A3C;
    border-radius: 980px;
    padding: 0.2rem 0.7rem;
    font-size: 0.75rem;
    margin: 0.2rem 0.2rem 0 0;
}
.conf-bar-bg {
    background: #E5E5EA;
    border-radius: 4px;
    height: 6px;
    margin-top: 0.5rem;
}
.conf-bar-fill-buy  { background: #34C759; border-radius: 4px; height: 6px; }
.conf-bar-fill-sell { background: #FF3B30; border-radius: 4px; height: 6px; }
.conf-bar-fill-watch{ background: #FF9F0A; border-radius: 4px; height: 6px; }

/* ── Section headers ───────────────────────────────── */
.section-header {
    font-size: 1.4rem;
    font-weight: 700;
    color: #1D1D1F;
    margin-bottom: 1rem;
}
.section-sub {
    font-size: 0.9rem;
    color: #86868B;
    margin-top: -0.6rem;
    margin-bottom: 1.2rem;
}

/* ── Fundamentals grid ─────────────────────────────── */
.fund-card {
    background: #FFFFFF;
    border-radius: 16px;
    padding: 1.4rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.fund-item { margin-bottom: 0.9rem; }
.fund-label {
    font-size: 0.75rem;
    color: #86868B;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    font-weight: 500;
}
.fund-value {
    font-size: 1.35rem;
    font-weight: 600;
    color: #1D1D1F;
}
.fund-value.green { color: #34C759; }
.fund-value.red   { color: #FF3B30; }

/* ── Page title ────────────────────────────────────── */
.page-title {
    font-size: 2rem;
    font-weight: 700;
    color: #1D1D1F;
    letter-spacing: -0.02em;
    margin-bottom: 0.2rem;
}
.page-subtitle {
    font-size: 1rem;
    color: #86868B;
    margin-bottom: 1.8rem;
}
</style>
"""


def inject(title: str = "", subtitle: str = "") -> None:
    """Inject Apple CSS and optional page title into the current page."""
    st.markdown(APPLE_CSS, unsafe_allow_html=True)
    if title:
        st.markdown(
            f'<p class="page-title">{title}</p>'
            f'<p class="page-subtitle">{subtitle}</p>',
            unsafe_allow_html=True,
        )


def card(html_body: str) -> None:
    st.markdown(f'<div class="signal-card">{html_body}</div>', unsafe_allow_html=True)

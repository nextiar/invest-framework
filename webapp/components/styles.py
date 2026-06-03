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
footer, #MainMenu { visibility: hidden; }
/* IMPORTANT: do NOT hide the whole stToolbar — the sidebar-expand button
   lives inside it. Hide only the deploy / menu / status sub-items. */
[data-testid="stStatusWidget"],
[data-testid="stMainMenuButton"],
[data-testid="stAppDeployButton"],
[data-testid="stToolbarActions"] { display: none !important; }

/* Keep the sidebar expand / collapse controls visible and clickable */
[data-testid="stToolbar"] { display: flex !important; }
[data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapseButton"] {
    visibility: visible !important;
}
/* Collapsed-state expand button → clear white pill so it's easy to find */
[data-testid="stExpandSidebarButton"] {
    background: #FFFFFF !important;
    border: 1px solid #E5E5EA !important;
    border-radius: 50% !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.12) !important;
    color: #1D1D1F !important;
}
[data-testid="stSidebarCollapseButton"] button {
    color: #1D1D1F !important;
}
.block-container {
    padding-top: 4.5rem;   /* clear the 60px fixed header so the top nav isn't clipped */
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

/* ── Feature navigation cards (Home) ───────────────── */
.nav-card {
    background: #FFFFFF;
    border-radius: 16px;
    padding: 1.3rem 1rem 1rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    text-align: center;
    margin-bottom: 0.6rem;
    transition: box-shadow 0.2s ease, transform 0.15s ease;
}
.nav-card:hover {
    box-shadow: 0 4px 16px rgba(0,0,0,0.10);
    transform: translateY(-2px);
}
.nav-card-icon { font-size: 1.8rem; line-height: 1; }
.nav-card-name { font-weight: 600; color: #1D1D1F; margin: 0.4rem 0 0.2rem; }
.nav-card-desc {
    font-size: 0.8rem; color: #86868B; line-height: 1.3; min-height: 2.1em;
}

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

/* ── Top nav bar ───────────────────────────────────── */
.inv-nav {
    display: flex;
    gap: 0.3rem;
    align-items: center;
    margin-bottom: 1.2rem;
    background: #FFFFFF;
    border-radius: 980px;
    padding: 0.35rem 0.7rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    width: fit-content;
}
.inv-nav a {
    text-decoration: none;
    color: #1D1D1F;
    font-size: 0.82rem;
    font-weight: 500;
    padding: 0.25rem 0.7rem;
    border-radius: 980px;
    transition: background 0.15s;
}
.inv-nav a:hover { background: #F2F2F7; }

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



_PAGES = [
    ("Home.py",            "🏠 Home"),
    ("pages/1_Signals.py",  "📊 Signals"),
    ("pages/2_Analyze.py",  "🔬 Analyze"),
    ("pages/3_Screener.py", "🔎 Screener"),
    ("pages/4_Portfolio.py","💼 Portfolio"),
]


def inject(title: str = "", subtitle: str = "") -> None:
    """Inject Apple CSS, top nav bar (st.page_link), and optional page title."""
    st.markdown(APPLE_CSS, unsafe_allow_html=True)

    # Top navigation pill bar using native Streamlit page links
    cols = st.columns(len(_PAGES))
    for col, (path, label) in zip(cols, _PAGES):
        with col:
            st.page_link(path, label=label, use_container_width=True)

    st.markdown("<div style='margin-bottom:0.5rem'></div>", unsafe_allow_html=True)

    if title:
        st.markdown(
            f'<p class="page-title">{title}</p>'
            f'<p class="page-subtitle">{subtitle}</p>',
            unsafe_allow_html=True,
        )


def card(html_body: str) -> None:
    st.markdown(f'<div class="signal-card">{html_body}</div>', unsafe_allow_html=True)

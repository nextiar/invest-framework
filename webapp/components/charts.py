"""Plotly chart builders — all return go.Figure objects."""
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Shared theme ──────────────────────────────────────────────────────────────
THEME = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="#FFFFFF",
    font=dict(family="-apple-system, BlinkMacSystemFont, 'Helvetica Neue'", color="#1D1D1F"),
    margin=dict(l=12, r=12, t=36, b=12),
    xaxis=dict(showgrid=False, zeroline=False, showline=False,
               tickfont=dict(color="#86868B", size=11)),
    yaxis=dict(showgrid=True, gridcolor="#F2F2F7", zeroline=False,
               tickfont=dict(color="#86868B", size=11)),
)

BLUE   = "#007AFF"
GREEN  = "#34C759"
RED    = "#FF3B30"
ORANGE = "#FF9F0A"
GRAY   = "#E5E5EA"


def _apply(fig: go.Figure, title: str = "") -> go.Figure:
    fig.update_layout(**THEME, title=dict(text=title, font=dict(size=15, weight=700), x=0.01))
    return fig


# ── 1. Candlestick + MA overlay ───────────────────────────────────────────────

def candlestick_chart(df: pd.DataFrame, title: str = "Price") -> go.Figure:
    """OHLCV candlestick with MA5 / MA20 / MA60 overlays."""
    df = df.copy()
    df.columns = [c.title() for c in df.columns]

    close = df["Close"]
    ma5  = close.rolling(5).mean()
    ma20 = close.rolling(20).mean()
    ma60 = close.rolling(60).mean()

    fig = go.Figure()

    fig.add_trace(go.Candlestick(
        x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=close,
        increasing_fillcolor=GREEN, increasing_line_color=GREEN,
        decreasing_fillcolor=RED,   decreasing_line_color=RED,
        name="Price", showlegend=False,
    ))
    for series, name, color in [
        (ma5, "MA5", "#FF9F0A"), (ma20, "MA20", BLUE), (ma60, "MA60", "#AF52DE"),
    ]:
        fig.add_trace(go.Scatter(
            x=df.index, y=series, name=name,
            line=dict(width=1.5, color=color), opacity=0.85,
        ))

    fig.update_layout(xaxis_rangeslider_visible=False)
    _apply(fig, title)
    fig.update_layout(
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                    font=dict(size=11), bgcolor="rgba(0,0,0,0)"),
        height=380,
    )
    return fig


# ── 2. Volume bars ────────────────────────────────────────────────────────────

def volume_chart(df: pd.DataFrame) -> go.Figure:
    df = df.copy()
    df.columns = [c.title() for c in df.columns]
    if "Volume" not in df.columns:
        return go.Figure()

    colors = [GREEN if c >= o else RED
              for c, o in zip(df["Close"], df["Open"])]
    avg20 = df["Volume"].rolling(20).mean()

    fig = go.Figure()
    fig.add_trace(go.Bar(x=df.index, y=df["Volume"], marker_color=colors,
                         opacity=0.7, name="Volume", showlegend=False))
    fig.add_trace(go.Scatter(x=df.index, y=avg20, name="Vol MA20",
                             line=dict(color=BLUE, width=1.5, dash="dot"),
                             showlegend=False))
    _apply(fig, "Volume")
    fig.update_layout(height=160)
    return fig


# ── 3. RSI ────────────────────────────────────────────────────────────────────

def rsi_chart(rsi: pd.Series) -> go.Figure:
    fig = go.Figure()
    fig.add_hrect(y0=70, y1=100, fillcolor=RED,   opacity=0.06, line_width=0)
    fig.add_hrect(y0=0,  y1=30,  fillcolor=GREEN, opacity=0.06, line_width=0)
    fig.add_hline(y=70, line_dash="dot", line_color=RED,   line_width=1.2, opacity=0.6)
    fig.add_hline(y=30, line_dash="dot", line_color=GREEN, line_width=1.2, opacity=0.6)
    fig.add_hline(y=50, line_dash="dot", line_color=GRAY,  line_width=1,   opacity=0.6)

    # Color line by zone
    colors = rsi.map(lambda v: RED if v > 70 else (GREEN if v < 30 else BLUE))
    fig.add_trace(go.Scatter(
        x=rsi.index, y=rsi, mode="lines",
        line=dict(color=BLUE, width=2),
        fill="tozeroy", fillcolor="rgba(0,122,255,0.05)",
        name="RSI(14)", showlegend=False,
    ))
    _apply(fig, "RSI (14)")
    fig.update_layout(height=180, yaxis=dict(range=[0, 100], **THEME["yaxis"]))
    return fig


# ── 4. MACD ───────────────────────────────────────────────────────────────────

def macd_chart(macd_line: pd.Series, signal_line: pd.Series, histogram: pd.Series) -> go.Figure:
    bar_colors = [GREEN if v >= 0 else RED for v in histogram]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=histogram.index, y=histogram, name="Histogram",
                         marker_color=bar_colors, opacity=0.6, showlegend=False))
    fig.add_trace(go.Scatter(x=macd_line.index, y=macd_line,
                             line=dict(color=BLUE, width=1.8), name="MACD"))
    fig.add_trace(go.Scatter(x=signal_line.index, y=signal_line,
                             line=dict(color=ORANGE, width=1.5, dash="dot"), name="Signal"))
    fig.add_hline(y=0, line_color=GRAY, line_width=1)
    _apply(fig, "MACD")
    fig.update_layout(
        height=180,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                    font=dict(size=11), bgcolor="rgba(0,0,0,0)"),
    )
    return fig


# ── 6. Index area chart (Home dashboard) ──────────────────────────────────────

def index_area_chart(series: pd.Series, title: str = "", up: bool = True) -> go.Figure:
    """Smooth area line for a market index, auto-zoomed to the data range."""
    color = GREEN if up else RED
    fill  = "rgba(52,199,89,0.10)" if up else "rgba(255,59,48,0.10)"
    fig = go.Figure(go.Scatter(
        x=series.index, y=series.values, mode="lines",
        line=dict(color=color, width=2),
        fill="tozeroy", fillcolor=fill,
        hovertemplate="%{x|%Y-%m-%d}<br><b>%{y:,.2f}</b><extra></extra>",
        showlegend=False,
    ))
    _apply(fig, title)
    lo, hi = float(series.min()), float(series.max())
    pad = (hi - lo) * 0.12 or 1.0
    fig.update_layout(height=300, yaxis=dict(**THEME["yaxis"], range=[lo - pad, hi + pad]))
    return fig


# ── 5. Screener scatter ───────────────────────────────────────────────────────

def screener_scatter(df: pd.DataFrame) -> go.Figure:
    """ROC20 vs RSI scatter — bubble size = price, color = MACD histogram sign."""
    if df.empty or "roc20" not in df.columns:
        return go.Figure()

    colors = df["macd_hist"].apply(lambda v: GREEN if v >= 0 else RED)

    fig = go.Figure(go.Scatter(
        x=df["roc20"], y=df["rsi14"],
        mode="markers+text",
        text=df["name"],
        textposition="top center",
        textfont=dict(size=10, color="#3A3A3C"),
        marker=dict(
            color=colors, size=12, opacity=0.75,
            line=dict(color="#FFFFFF", width=1.5),
        ),
        customdata=df[["code", "price"]].values,
        hovertemplate="<b>%{text}</b><br>Code: %{customdata[0]}<br>"
                      "ROC20: %{x:.1f}%<br>RSI: %{y:.1f}<br>"
                      "Price: ₩%{customdata[1]:,.0f}<extra></extra>",
    ))

    fig.add_vline(x=0,  line_color=GRAY, line_width=1)
    fig.add_hline(y=70, line_color=RED,   line_dash="dot", line_width=1.2, opacity=0.5)
    fig.add_hline(y=30, line_color=GREEN, line_dash="dot", line_width=1.2, opacity=0.5)
    fig.add_hline(y=50, line_color=GRAY,  line_dash="dot", line_width=1,   opacity=0.5)

    _apply(fig, "ROC(20) vs RSI — green = MACD positive, red = negative")
    fig.update_layout(
        height=420,
        xaxis=dict(**THEME["xaxis"], title="20-day ROC (%)"),
        yaxis=dict(**THEME["yaxis"], title="RSI(14)", range=[10, 90]),
    )
    return fig

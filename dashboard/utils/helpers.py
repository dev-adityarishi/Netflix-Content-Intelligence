"""Small formatting / misc helpers reused across pages and components."""

import pandas as pd


def format_number(n) -> str:
    """1234 -> '1,234'; handles None/NaN gracefully."""
    if n is None or (isinstance(n, float) and pd.isna(n)):
        return "—"
    return f"{n:,.0f}" if isinstance(n, (int, float)) and n == int(n) else f"{n:,}"


def format_date(d) -> str:
    if d is None or pd.isna(d):
        return "—"
    return pd.Timestamp(d).strftime("%b %d, %Y")


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


NETFLIX_RED = "#E50914"
NETFLIX_DARK = "#141414"
NETFLIX_GRAY = "#B3B3B3"
CHART_COLORWAY = [
    "#E50914", "#F5F5F1", "#B3B3B3", "#831010", "#FF6B6B",
    "#564D4D", "#E87C7C", "#831B1B", "#2F2F2F", "#FFC1C1",
]


def apply_plotly_theme(fig, height: int = 420):
    """Apply consistent dark Netflix styling to any Plotly figure."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Helvetica, Arial, sans-serif", color="#F5F5F1", size=13),
        colorway=CHART_COLORWAY,
        height=height,
        margin=dict(l=10, r=10, t=50, b=10),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor="#1F1F1F", font_size=13),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.08)", zerolinecolor="rgba(255,255,255,0.08)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.08)", zerolinecolor="rgba(255,255,255,0.08)")
    return fig

"""Reusable KPI card grid, styled like a real BI dashboard."""

import streamlit as st
from utils.helpers import format_number, format_date


def render_kpi_cards(kpis: dict):
    cards = [
        ("Total Titles", format_number(kpis["total_titles"]), "🎬"),
        ("Movies", format_number(kpis["total_movies"]), "🎥"),
        ("TV Shows", format_number(kpis["total_tvshows"]), "📺"),
        ("Countries", format_number(kpis["total_countries"]), "🌍"),
        ("Genres", format_number(kpis["total_genres"]), "🎭"),
        ("Directors", format_number(kpis["total_directors"]), "🎬"),
        ("Actors", format_number(kpis["total_actors"]), "🌟"),
        ("Avg. Runtime", f"{kpis['avg_runtime']} min" if kpis["avg_runtime"] else "—", "⏱️"),
        ("Avg. Seasons", f"{kpis['avg_seasons']}" if kpis["avg_seasons"] else "—", "📚"),
        ("Latest Added", format_date(kpis["latest_added"]), "🆕"),
    ]

    st.markdown(_CARD_CSS, unsafe_allow_html=True)
    cols = st.columns(5)
    for i, (label, value, icon) in enumerate(cards):
        with cols[i % 5]:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-icon">{icon}</div>
                    <div class="kpi-value">{value}</div>
                    <div class="kpi-label">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        if i % 5 == 4 and i != len(cards) - 1:
            cols = st.columns(5)


_CARD_CSS = """
<style>
.kpi-card {
    background: linear-gradient(145deg, #1F1F1F 0%, #181818 100%);
    border: 1px solid #2A2A2A;
    border-radius: 12px;
    padding: 1.1rem 1rem;
    margin-bottom: 1rem;
    text-align: center;
    transition: border-color 0.2s ease, transform 0.2s ease;
}
.kpi-card:hover {
    border-color: #E50914;
    transform: translateY(-2px);
}
.kpi-icon { font-size: 1.4rem; margin-bottom: 0.3rem; }
.kpi-value {
    font-size: 1.6rem;
    font-weight: 800;
    color: #F5F5F1;
    line-height: 1.1;
}
.kpi-label {
    font-size: 0.78rem;
    color: #B3B3B3;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    margin-top: 0.2rem;
}
</style>
"""

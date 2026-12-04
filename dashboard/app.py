"""
Netflix Content Intelligence Dashboard — entry point (Home page).

Run with:  streamlit run app.py    (from inside the dashboard/ folder)
"""

from pathlib import Path
import streamlit as st

from utils.loader import load_unique_titles, load_exploded_data, get_kpi_summary
from utils.preprocessing import apply_filters, top_n_by_titles
from components.sidebar import render_sidebar
from components.cards import render_kpi_cards
from components.charts import bar_chart, donut_chart
from components.splash import render_splash

st.set_page_config(
    page_title="Netflix Content Intelligence",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS_PATH = Path(__file__).parent / "assets" / "css.css"
st.markdown(f"<style>{CSS_PATH.read_text()}</style>", unsafe_allow_html=True)

# ---------------------------------------------------------------- splash
# Shown once per browser session. Returns True (and the sidebar/dashboard
# below never renders) until the user clicks "Enter Dashboard".
if render_splash():
    st.stop()

# ---------------------------------------------------------------- sidebar
filters = render_sidebar()

# ---------------------------------------------------------------- data
exploded_df = apply_filters(load_exploded_data(), filters)
unique_df = apply_filters(load_unique_titles(), filters)

# ---------------------------------------------------------------- hero
st.markdown(
    """
    <div class="hero-banner">
        <span style="color:#E50914; font-size:2.2rem; font-weight:900;">NETFLIX</span>
        <span style="color:#F5F5F1; font-size:2.2rem; font-weight:300;"> Content Intelligence Dashboard</span>
        <p style="color:#B3B3B3; margin-top:0.4rem; font-size:1rem;">
            An executive view of Netflix's global content library — built on top of a
            full exploratory data analysis covering cleaning, feature engineering,
            genre/country/actor/director analysis, and business recommendations.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

if unique_df.empty:
    st.warning("No titles match the current filter selection. Try widening your filters in the sidebar.")
    st.stop()

# ---------------------------------------------------------------- KPIs
st.markdown('<div class="section-title">📊 Executive Summary</div>', unsafe_allow_html=True)
kpis = get_kpi_summary(unique_df=unique_df, exploded_df=exploded_df)
render_kpi_cards(kpis)

# ---------------------------------------------------------------- content mix + top genres
col1, col2 = st.columns([1, 1.3])

with col1:
    type_counts = unique_df["type"].value_counts().reset_index()
    type_counts.columns = ["type", "count"]
    st.plotly_chart(
        donut_chart(type_counts, "type", "count", "Movies vs TV Shows"),
        use_container_width=True,
    )

with col2:
    top_genres = top_n_by_titles(exploded_df, "listed_in", n=10)
    st.plotly_chart(
        bar_chart(top_genres, "count", "listed_in", "Top 10 Genres", orientation="h"),
        use_container_width=True,
    )

# ---------------------------------------------------------------- top countries + recent additions
col3, col4 = st.columns([1.3, 1])

with col3:
    top_countries = top_n_by_titles(exploded_df, "country", n=10)
    st.plotly_chart(
        bar_chart(top_countries, "country", "count", "Top 10 Countries by Content Volume"),
        use_container_width=True,
    )

with col4:
    recent = unique_df.dropna(subset=["date_added"]).sort_values("date_added", ascending=False)
    recent = recent[["title", "type", "date_added"]].head(8)
    recent["date_added"] = recent["date_added"].dt.strftime("%b %d, %Y")
    st.markdown("**🆕 Recently Added**")
    st.dataframe(recent, hide_index=True, use_container_width=True, height=310)

# ---------------------------------------------------------------- top insights
st.markdown('<div class="section-title">💡 Top Insights</div>', unsafe_allow_html=True)

insight_cols = st.columns(3)
insights = [
    "Nearly 70% of Netflix's library is Movies, with TV Shows making up the remaining ~30%.",
    "The United States, India, and the United Kingdom are the top three content-producing countries.",
    "Content acquisition accelerated sharply after 2015, peaking in the years just before 2020.",
    "Dramas, International Movies, and Comedies are the most common genres platform-wide.",
    "TV-MA and TV-14 are the two most frequent content ratings, reflecting a largely mature-audience catalog.",
    "Most content is added to the platform with little to no delay after its official release year.",
]
for i, text in enumerate(insights):
    with insight_cols[i % 3]:
        st.markdown(f'<div class="insight-card">{text}</div>', unsafe_allow_html=True)

st.markdown(
    """
    <p style="color:#666; font-size:0.8rem; margin-top:1.5rem;">
    Use the pages in the left sidebar to explore Content, Geography, Genres, Time Trends,
    Directors, Actors, Correlations, Word Clouds, and full Business Insights in depth.
    </p>
    """,
    unsafe_allow_html=True,
)

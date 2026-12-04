from pathlib import Path
import streamlit as st

from utils.loader import load_unique_titles, load_exploded_data, get_kpi_summary
from utils.preprocessing import apply_filters
from components.sidebar import render_sidebar

st.set_page_config(page_title="Business Insights", page_icon="💡", layout="wide")
CSS_PATH = Path(__file__).parent.parent / "assets" / "css.css"
st.markdown(f"<style>{CSS_PATH.read_text()}</style>", unsafe_allow_html=True)

filters = render_sidebar()
unique_df = apply_filters(load_unique_titles(), filters)
exploded_df = apply_filters(load_exploded_data(), filters)

st.title("💡 Business Insights & Recommendations")
st.caption("Findings carried over directly from the notebook's EDA, section by section.")

if unique_df.empty:
    st.warning("No titles match the current filters.")
    st.stop()

st.markdown('<div class="section-title">📌 Key Findings</div>', unsafe_allow_html=True)

findings = [
    "**Content Mix** — Roughly 70% of the catalog is Movies and 30% TV Shows, a ratio that has "
    "held fairly steady even as total volume has grown.",
    "**Acquisition Timeline** — Netflix's content library expanded sharply from 2015 onward, with "
    "acquisition activity peaking in the years just before 2020 before leveling off.",
    "**Geographic Concentration** — The United States, India, and the United Kingdom together "
    "account for a large share of all titles, though the platform draws content from dozens of countries.",
    "**Genre Concentration** — Dramas, International Movies, and Comedies are the most represented "
    "genres; genre preference also varies meaningfully by country and by director.",
    "**Ratings Skew Mature** — TV-MA and TV-14 are the two most common ratings across both Movies "
    "and TV Shows, indicating a catalog weighted toward mature and teen audiences.",
    "**Runtime & Seasons** — Most movies run 90-120 minutes; most TV shows ship with a single season, "
    "with a steep drop-off in titles that reach multiple seasons.",
    "**Upload Timing** — The overwhelming majority of titles are added to the platform in the same "
    "year they are released, with near-zero lag between release and platform availability.",
    "**Actor & Director Patterns** — A small group of prolific directors and actors — concentrated "
    "heavily in Indian and American cinema — account for a disproportionate share of titles, and "
    "certain actor-director pairs recur often enough to suggest long-running creative partnerships.",
    "**Best Launch Timing** — Historically, Fridays, Saturdays, and Sundays see the heaviest release "
    "activity for both Movies and TV Shows, aligning with typical weekend viewing behavior.",
]

for f in findings:
    st.markdown(f'<div class="insight-card">{f}</div>', unsafe_allow_html=True)

st.markdown('<div class="section-title">🚀 Recommendations for Business Growth</div>', unsafe_allow_html=True)

recommendations = [
    "Invest further in high-performing genres (Dramas, International content, Comedies) while "
    "testing under-represented genres in high-growth countries to diversify the catalog.",
    "Expand content sourcing from countries beyond the current top 3 to reduce concentration risk "
    "and capture regional subscriber growth.",
    "Time major releases around Friday-Sunday to align with observed peak viewing and release patterns.",
    "Continue prioritizing rapid release-to-platform turnaround, since near-zero upload lag appears "
    "to already be standard practice and a competitive strength.",
    "Deepen relationships with recurring high-output actor-director pairs, which may indicate strong "
    "audience affinity and lower production risk.",
    "Monitor the TV Show single-season drop-off rate; renewing promising shows for additional seasons "
    "could improve retention where multi-season content already performs well.",
]

for i, r in enumerate(recommendations, 1):
    st.markdown(f'<div class="insight-card">**{i}.** {r}</div>', unsafe_allow_html=True)

st.markdown('<div class="section-title">📊 Filtered Selection Summary</div>', unsafe_allow_html=True)
kpis = get_kpi_summary(unique_df=unique_df, exploded_df=exploded_df)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Titles in Selection", f"{kpis['total_titles']:,}")
c2.metric("Movies", f"{kpis['total_movies']:,}")
c3.metric("TV Shows", f"{kpis['total_tvshows']:,}")
c4.metric("Countries Represented", f"{kpis['total_countries']:,}")

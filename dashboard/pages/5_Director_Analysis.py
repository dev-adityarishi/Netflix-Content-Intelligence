from pathlib import Path
import streamlit as st

from utils.loader import load_exploded_data, UNKNOWN_DIRECTOR
from utils.preprocessing import apply_filters, top_n_by_titles
from components.sidebar import render_sidebar
from components.charts import bar_chart, line_chart
from components.tables import render_table

st.set_page_config(page_title="Director Analysis", page_icon="🎬", layout="wide")
CSS_PATH = Path(__file__).parent.parent / "assets" / "css.css"
st.markdown(f"<style>{CSS_PATH.read_text()}</style>", unsafe_allow_html=True)

filters = render_sidebar()
exploded_df = apply_filters(load_exploded_data(), filters)
known_df = exploded_df[exploded_df["director"] != UNKNOWN_DIRECTOR]

st.title("🎬 Director Analysis")
st.caption("Who is producing the most content on the platform, and how productivity trends over time.")

if known_df.empty:
    st.warning("No directors match the current filters.")
    st.stop()

col1, col2 = st.columns(2)
with col1:
    top_directors = top_n_by_titles(known_df, "director", n=15)
    st.plotly_chart(
        bar_chart(top_directors, "director", "count", "Top 15 Directors by Title Count"),
        use_container_width=True,
    )
with col2:
    movies_only = known_df[known_df["type"] == "Movie"]
    top_movie_dirs = top_n_by_titles(movies_only, "director", n=15)
    st.plotly_chart(
        bar_chart(top_movie_dirs, "director", "count", "Top 15 Directors — Movies Only"),
        use_container_width=True,
    )

st.markdown('<div class="section-title">📈 Director Productivity Over Time</div>', unsafe_allow_html=True)
top5 = top_n_by_titles(known_df, "director", n=5)["director"].tolist()
productivity = (
    known_df[known_df["director"].isin(top5)]
    .drop_duplicates(subset=["show_id", "director"])
    .groupby(["release_year", "director"])["show_id"]
    .nunique()
    .reset_index(name="count")
)
st.plotly_chart(
    line_chart(productivity, "release_year", "count", color="director", title="Top 5 Directors — Titles per Release Year"),
    use_container_width=True,
)

render_table(top_n_by_titles(known_df, "director", n=50), key="director_table", download_name="director_analysis.csv")

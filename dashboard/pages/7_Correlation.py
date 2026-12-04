from pathlib import Path
import streamlit as st

from utils.loader import load_movies_data, load_tvshows_data
from utils.preprocessing import apply_filters
from components.sidebar import render_sidebar
from components.charts import heatmap, scatter_chart

st.set_page_config(page_title="Correlation Analysis", page_icon="🔗", layout="wide")
CSS_PATH = Path(__file__).parent.parent / "assets" / "css.css"
st.markdown(f"<style>{CSS_PATH.read_text()}</style>", unsafe_allow_html=True)

filters = render_sidebar()
movies_df = apply_filters(load_movies_data(), filters).copy()
tv_df = apply_filters(load_tvshows_data(), filters).copy()

st.title("🔗 Correlation Analysis")
st.caption("Relationships between release year, platform-added year, runtime, and season count.")

if movies_df.empty and tv_df.empty:
    st.warning("No titles match the current filters.")
    st.stop()

tab1, tab2 = st.tabs(["Movies", "TV Shows"])

with tab1:
    if movies_df.empty:
        st.info("No movies match the current filters.")
    else:
        movies_df["days_to_add"] = (movies_df["year_added"] - movies_df["release_year"])
        num_cols = ["release_year", "year_added", "runtime_in_mins", "days_to_add"]
        corr = movies_df[num_cols].corr()
        col1, col2 = st.columns([1, 1])
        with col1:
            st.plotly_chart(heatmap(corr, "Movie Feature Correlation"), use_container_width=True)
        with col2:
            st.plotly_chart(
                scatter_chart(movies_df, "release_year", "runtime_in_mins",
                              title="Release Year vs Runtime"),
                use_container_width=True,
            )

with tab2:
    if tv_df.empty:
        st.info("No TV shows match the current filters.")
    else:
        tv_df["days_to_add"] = (tv_df["year_added"] - tv_df["release_year"])
        num_cols = ["release_year", "year_added", "no_of_seasons", "days_to_add"]
        corr = tv_df[num_cols].corr()
        col1, col2 = st.columns([1, 1])
        with col1:
            st.plotly_chart(heatmap(corr, "TV Show Feature Correlation"), use_container_width=True)
        with col2:
            st.plotly_chart(
                scatter_chart(tv_df, "release_year", "no_of_seasons",
                              title="Release Year vs Number of Seasons"),
                use_container_width=True,
            )

st.markdown(
    """
    <p style="color:#666; font-size:0.82rem; margin-top:1rem;">
    "days_to_add" approximates year_added minus release_year; correlations near the notebook's
    findings are expected to be weak, since most titles are added the same year they're released.
    </p>
    """,
    unsafe_allow_html=True,
)

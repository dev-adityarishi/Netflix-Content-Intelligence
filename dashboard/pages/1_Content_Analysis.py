from pathlib import Path
import streamlit as st

from utils.loader import load_unique_titles, load_exploded_data, load_movies_data, load_tvshows_data
from utils.preprocessing import apply_filters
from components.sidebar import render_sidebar
from components.charts import donut_chart, histogram, bar_chart
from components.tables import render_table

st.set_page_config(page_title="Content Analysis", page_icon="🎥", layout="wide")
CSS_PATH = Path(__file__).parent.parent / "assets" / "css.css"
st.markdown(f"<style>{CSS_PATH.read_text()}</style>", unsafe_allow_html=True)

filters = render_sidebar()

unique_df = apply_filters(load_unique_titles(), filters)
movies_df = apply_filters(load_movies_data(), filters)
tv_df = apply_filters(load_tvshows_data(), filters)

st.title("🎥 Content Analysis")
st.caption("Movies vs TV Shows, ratings, runtime and season distributions across the filtered library.")

if unique_df.empty:
    st.warning("No titles match the current filters.")
    st.stop()

tab1, tab2, tab3 = st.tabs(["Movies vs TV Shows", "Ratings Distribution", "Runtime & Seasons"])

with tab1:
    col1, col2 = st.columns([1, 1.4])
    with col1:
        type_counts = unique_df["type"].value_counts().reset_index()
        type_counts.columns = ["type", "count"]
        st.plotly_chart(donut_chart(type_counts, "type", "count", "Content Mix"), use_container_width=True)
    with col2:
        by_year = unique_df.groupby(["release_year", "type"]).size().reset_index(name="count")
        st.plotly_chart(
            bar_chart(by_year, "release_year", "count", "Movies vs TV Shows by Release Year"),
            use_container_width=True,
        )
    render_table(unique_df[["title", "type", "rating", "release_year", "country"]],
                 key="content_mix_table", download_name="content_mix.csv")

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        rating_counts = unique_df["rating"].value_counts().reset_index()
        rating_counts.columns = ["rating", "count"]
        st.plotly_chart(
            bar_chart(rating_counts, "rating", "count", "Ratings Distribution (All Content)"),
            use_container_width=True,
        )
    with col2:
        rating_by_type = unique_df.groupby(["rating", "type"]).size().reset_index(name="count")
        from components.charts import grouped_bar
        st.plotly_chart(
            grouped_bar(rating_by_type, "rating", "count", "type", "Ratings by Content Type"),
            use_container_width=True,
        )

with tab3:
    col1, col2 = st.columns(2)
    with col1:
        if not movies_df.empty:
            st.plotly_chart(
                histogram(movies_df, "runtime_in_mins", "Movie Runtime Distribution (mins)"),
                use_container_width=True,
            )
        else:
            st.info("No movies match the current filters.")
    with col2:
        if not tv_df.empty:
            season_counts = tv_df["no_of_seasons"].value_counts().sort_index().reset_index()
            season_counts.columns = ["no_of_seasons", "count"]
            st.plotly_chart(
                bar_chart(season_counts, "no_of_seasons", "count", "TV Show Season Count Distribution"),
                use_container_width=True,
            )
        else:
            st.info("No TV shows match the current filters.")

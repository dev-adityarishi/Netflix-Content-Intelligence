from pathlib import Path
import streamlit as st

from utils.loader import load_exploded_data
from utils.preprocessing import apply_filters, top_n_by_titles
from components.sidebar import render_sidebar
from components.charts import bar_chart, line_chart, donut_chart, grouped_bar
from components.tables import render_table

st.set_page_config(page_title="Genre Analysis", page_icon="🎭", layout="wide")
CSS_PATH = Path(__file__).parent.parent / "assets" / "css.css"
st.markdown(f"<style>{CSS_PATH.read_text()}</style>", unsafe_allow_html=True)

filters = render_sidebar()
exploded_df = apply_filters(load_exploded_data(), filters)

st.title("🎭 Genre Analysis")
st.caption("Which genres dominate the catalog, and how genre mix differs by content type and over time.")

if exploded_df.empty:
    st.warning("No titles match the current filters.")
    st.stop()

col1, col2 = st.columns([1.3, 1])
with col1:
    top_genres = top_n_by_titles(exploded_df, "listed_in", n=15)
    st.plotly_chart(
        bar_chart(top_genres, "listed_in", "count", "Top 15 Genres", orientation="v"),
        use_container_width=True,
    )
with col2:
    top10 = top_n_by_titles(exploded_df, "listed_in", n=10)
    st.plotly_chart(
        donut_chart(top10, "listed_in", "count", "Top 10 Genre Share"),
        use_container_width=True,
    )

st.markdown('<div class="section-title">📈 Genre Growth Over Time</div>', unsafe_allow_html=True)
top6 = top_n_by_titles(exploded_df, "listed_in", n=6)["listed_in"].tolist()
growth = (
    exploded_df[exploded_df["listed_in"].isin(top6)]
    .drop_duplicates(subset=["show_id", "listed_in"])
    .groupby(["year_added", "listed_in"])["show_id"]
    .nunique()
    .reset_index(name="count")
)
st.plotly_chart(
    line_chart(growth, "year_added", "count", color="listed_in", title="Top 6 Genres — Yearly Additions"),
    use_container_width=True,
)

st.markdown('<div class="section-title">⚖️ Genre Comparison: Movies vs TV Shows</div>', unsafe_allow_html=True)
top8 = top_n_by_titles(exploded_df, "listed_in", n=8)["listed_in"].tolist()
by_type = (
    exploded_df[exploded_df["listed_in"].isin(top8)]
    .drop_duplicates(subset=["show_id", "listed_in", "type"])
    .groupby(["listed_in", "type"])["show_id"]
    .nunique()
    .reset_index(name="count")
)
st.plotly_chart(
    grouped_bar(by_type, "listed_in", "count", "type", "Top Genres by Content Type"),
    use_container_width=True,
)

render_table(top_n_by_titles(exploded_df, "listed_in", n=50), key="genre_table", download_name="genre_analysis.csv")

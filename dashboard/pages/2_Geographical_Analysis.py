from pathlib import Path
import streamlit as st

from utils.loader import load_exploded_data
from utils.preprocessing import apply_filters, top_n_by_titles
from components.sidebar import render_sidebar
from components.charts import choropleth_map, bar_chart, line_chart
from components.tables import render_table

st.set_page_config(page_title="Geographical Analysis", page_icon="🌍", layout="wide")
CSS_PATH = Path(__file__).parent.parent / "assets" / "css.css"
st.markdown(f"<style>{CSS_PATH.read_text()}</style>", unsafe_allow_html=True)

filters = render_sidebar()
exploded_df = apply_filters(load_exploded_data(), filters)

st.title("🌍 Geographical Analysis")
st.caption("Where Netflix content is produced, and how that has shifted over time.")

if exploded_df.empty:
    st.warning("No titles match the current filters.")
    st.stop()

country_counts = exploded_df.drop_duplicates(subset=["show_id", "country"]).groupby("country")["show_id"].nunique().reset_index(name="count")

st.plotly_chart(
    choropleth_map(country_counts, "country", "count", "Global Content Distribution"),
    use_container_width=True,
)

col1, col2 = st.columns(2)
with col1:
    top_countries = top_n_by_titles(exploded_df, "country", n=15)
    st.plotly_chart(
        bar_chart(top_countries, "country", "count", "Top 15 Countries by Content Volume"),
        use_container_width=True,
    )

with col2:
    top5 = top_n_by_titles(exploded_df, "country", n=5)["country"].tolist()
    growth = (
        exploded_df[exploded_df["country"].isin(top5)]
        .drop_duplicates(subset=["show_id", "country"])
        .groupby(["year_added", "country"])["show_id"]
        .nunique()
        .reset_index(name="count")
    )
    st.plotly_chart(
        line_chart(growth, "year_added", "count", color="country", title="Top 5 Countries — Growth Over Time"),
        use_container_width=True,
    )

st.markdown('<div class="section-title">📋 Country Detail Table</div>', unsafe_allow_html=True)
render_table(country_counts.sort_values("count", ascending=False), key="country_table", download_name="country_analysis.csv")

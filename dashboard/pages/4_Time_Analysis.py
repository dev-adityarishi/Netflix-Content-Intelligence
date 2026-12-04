from pathlib import Path
import streamlit as st
import pandas as pd

from utils.loader import load_unique_titles
from utils.preprocessing import apply_filters
from components.sidebar import render_sidebar
from components.charts import line_chart, bar_chart, area_chart

st.set_page_config(page_title="Time Analysis", page_icon="🕒", layout="wide")
CSS_PATH = Path(__file__).parent.parent / "assets" / "css.css"
st.markdown(f"<style>{CSS_PATH.read_text()}</style>", unsafe_allow_html=True)

filters = render_sidebar()
unique_df = apply_filters(load_unique_titles(), filters)

st.title("🕒 Time Analysis")
st.caption("Release trends, platform acquisition trends, and upload timing patterns.")

if unique_df.empty:
    st.warning("No titles match the current filters.")
    st.stop()

col1, col2 = st.columns(2)
with col1:
    release_trend = unique_df.groupby(["release_year", "type"]).size().reset_index(name="count")
    st.plotly_chart(
        line_chart(release_trend, "release_year", "count", color="type", title="Release Year Trend"),
        use_container_width=True,
    )
with col2:
    added_trend = unique_df.groupby(["year_added", "type"]).size().reset_index(name="count")
    st.plotly_chart(
        area_chart(added_trend, "year_added", "count", color="type", title="Added Year Trend (Platform Acquisition)"),
        use_container_width=True,
    )

st.markdown('<div class="section-title">📆 Monthly Upload Pattern</div>', unsafe_allow_html=True)
month_order = ["January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November", "December"]
monthly = unique_df.dropna(subset=["month_added"]).groupby("month_added").size().reindex(month_order).reset_index()
monthly.columns = ["month_added", "count"]
st.plotly_chart(
    bar_chart(monthly, "month_added", "count", "Titles Added by Month (All Years)"),
    use_container_width=True,
)

st.markdown('<div class="section-title">📅 Weekday Upload Pattern</div>', unsafe_allow_html=True)
weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
weekday = unique_df.dropna(subset=["weekday_added"]).groupby("weekday_added").size().reindex(weekday_order).reset_index()
weekday.columns = ["weekday_added", "count"]
st.plotly_chart(
    bar_chart(weekday, "weekday_added", "count", "Titles Added by Day of Week"),
    use_container_width=True,
)

st.markdown('<div class="section-title">⏳ Cumulative Library Growth</div>', unsafe_allow_html=True)
cumulative = unique_df.groupby("year_added").size().sort_index().cumsum().reset_index()
cumulative.columns = ["year_added", "cumulative_titles"]
st.plotly_chart(
    area_chart(cumulative, "year_added", "cumulative_titles", title="Cumulative Titles Over Time"),
    use_container_width=True,
)

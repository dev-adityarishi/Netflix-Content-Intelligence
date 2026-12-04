from pathlib import Path
import streamlit as st

from utils.loader import load_exploded_data, UNKNOWN_CAST, UNKNOWN_DIRECTOR
from utils.preprocessing import apply_filters, top_n_by_titles
from components.sidebar import render_sidebar
from components.charts import bar_chart
from components.tables import render_table

st.set_page_config(page_title="Actor Analysis", page_icon="🌟", layout="wide")
CSS_PATH = Path(__file__).parent.parent / "assets" / "css.css"
st.markdown(f"<style>{CSS_PATH.read_text()}</style>", unsafe_allow_html=True)

filters = render_sidebar()
exploded_df = apply_filters(load_exploded_data(), filters)
known_cast = exploded_df[exploded_df["cast"] != UNKNOWN_CAST]

st.title("🌟 Actor Analysis")
st.caption("The most frequently cast actors, and which actor-director pairs collaborate the most.")

if known_cast.empty:
    st.warning("No actors match the current filters.")
    st.stop()

col1, col2 = st.columns(2)
with col1:
    top_actors = top_n_by_titles(known_cast, "cast", n=15)
    st.plotly_chart(
        bar_chart(top_actors, "cast", "count", "Top 15 Actors by Title Count"),
        use_container_width=True,
    )
with col2:
    movies_only = known_cast[known_cast["type"] == "Movie"]
    top_movie_actors = top_n_by_titles(movies_only, "cast", n=15)
    st.plotly_chart(
        bar_chart(top_movie_actors, "cast", "count", "Top 15 Actors — Movies Only"),
        use_container_width=True,
    )

st.markdown('<div class="section-title">🤝 Actor–Director Collaboration</div>', unsafe_allow_html=True)
pairs_df = exploded_df[
    (exploded_df["cast"] != UNKNOWN_CAST) & (exploded_df["director"] != UNKNOWN_DIRECTOR)
]
pairs = (
    pairs_df.drop_duplicates(subset=["show_id", "cast", "director"])
    .groupby(["director", "cast"])["show_id"]
    .nunique()
    .reset_index(name="count")
    .sort_values("count", ascending=False)
    .head(15)
)
pairs["pair"] = pairs["director"] + " ↔ " + pairs["cast"]
st.plotly_chart(
    bar_chart(pairs, "pair", "count", "Top 15 Actor–Director Pairs", orientation="h"),
    use_container_width=True,
)

render_table(top_n_by_titles(known_cast, "cast", n=50), key="actor_table", download_name="actor_analysis.csv")

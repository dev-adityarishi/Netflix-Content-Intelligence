from pathlib import Path
import streamlit as st
from wordcloud import WordCloud
import matplotlib.pyplot as plt

from utils.loader import load_exploded_data, load_unique_titles, UNKNOWN_CAST, UNKNOWN_DIRECTOR
from utils.preprocessing import apply_filters
from components.sidebar import render_sidebar

st.set_page_config(page_title="Word Clouds", page_icon="☁️", layout="wide")
CSS_PATH = Path(__file__).parent.parent / "assets" / "css.css"
st.markdown(f"<style>{CSS_PATH.read_text()}</style>", unsafe_allow_html=True)

filters = render_sidebar()
unique_df = apply_filters(load_unique_titles(), filters)
exploded_df = apply_filters(load_exploded_data(), filters)

st.title("☁️ Word Clouds")
st.caption("Visual frequency of titles, directors, and actors in the filtered library.")

if unique_df.empty:
    st.warning("No titles match the current filters.")
    st.stop()


def render_wordcloud(text: str, title: str):
    if not text.strip():
        st.info(f"Not enough data to build a {title} word cloud for this selection.")
        return
    wc = WordCloud(
        width=1000, height=500, background_color="#141414",
        colormap="Reds", max_words=120, prefer_horizontal=0.9,
    ).generate(text)
    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor("#141414")
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    ax.set_title(title, color="#F5F5F1", fontsize=14, fontweight="bold")
    st.pyplot(fig, use_container_width=True)


tab1, tab2, tab3 = st.tabs(["Title Word Cloud", "Director Word Cloud", "Actor Word Cloud"])

with tab1:
    text = " ".join(unique_df["title"].dropna().astype(str))
    render_wordcloud(text, "Titles")

with tab2:
    known = exploded_df[exploded_df["director"] != UNKNOWN_DIRECTOR]
    text = " ".join(known["director"].dropna().astype(str).str.replace(" ", "_"))
    render_wordcloud(text, "Directors")

with tab3:
    known = exploded_df[exploded_df["cast"] != UNKNOWN_CAST]
    text = " ".join(known["cast"].dropna().astype(str).str.replace(" ", "_"))
    render_wordcloud(text, "Actors")

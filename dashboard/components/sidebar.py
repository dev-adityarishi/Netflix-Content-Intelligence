"""Global sidebar: renders every filter and returns the selections as a dict."""

import streamlit as st
from utils.loader import (
    get_filter_options,
    get_runtime_bounds,
    get_seasons_bounds,
)


def render_sidebar() -> dict:
    try:
        opts = get_filter_options()
        runtime_lo, runtime_hi = get_runtime_bounds()
        seasons_lo, seasons_hi = get_seasons_bounds()
    except Exception as e:
        st.sidebar.error(f"Sidebar initialization failed:\n{e}")
        return {}

    with st.sidebar:

        # ---------- Branding ----------
        st.markdown("---")

        st.markdown(
            """
            <h2 style="text-align:center;
                       color:#E50914;
                       margin-bottom:0;
                       font-weight:800;">
                NETFLIX
            </h2>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <p style="text-align:center;
                      color:#B3B3B3;
                      letter-spacing:2px;
                      font-size:13px;
                      margin-top:-8px;">
                CONTENT INTELLIGENCE
            </p>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        # ---------- Filters ----------
        search_title = st.text_input(
            "🔎 Search Title",
            placeholder="e.g. Stranger Things",
        )

        content_type = st.multiselect(
            "Content Type",
            opts["type"],
        )

        country = st.multiselect(
            "Country",
            opts["country"],
        )

        genre = st.multiselect(
            "Genre",
            opts["genre"],
        )

        director = st.multiselect(
            "Director",
            opts["director"],
        )

        actor = st.multiselect(
            "Actor",
            opts["actor"],
        )

        rating = st.multiselect(
            "Rating",
            opts["rating"],
        )

        release_year = st.slider(
            "Release Year",
            opts["release_year_min"],
            opts["release_year_max"],
            (
                opts["release_year_min"],
                opts["release_year_max"],
            ),
        )

        added_year = st.slider(
            "Added Year",
            opts["added_year_min"],
            opts["added_year_max"],
            (
                opts["added_year_min"],
                opts["added_year_max"],
            ),
        )

        runtime = st.slider(
            "Runtime (Movies)",
            runtime_lo,
            runtime_hi,
            (runtime_lo, runtime_hi),
        )

        seasons = st.slider(
            "TV Seasons",
            seasons_lo,
            seasons_hi,
            (seasons_lo, seasons_hi),
        )

        st.divider()

        if st.button(
            "🔄 Reset Filters",
            use_container_width=True,
        ):
            st.rerun()

        st.caption(
            "Built from the Netflix EDA notebook • Data as of last refresh"
        )

    return {
        "search_title": search_title,
        "content_type": content_type,
        "country": country,
        "genre": genre,
        "director": director,
        "actor": actor,
        "rating": rating,
        "release_year": release_year,
        "added_year": added_year,
        "runtime": runtime,
        "seasons": seasons,
    }
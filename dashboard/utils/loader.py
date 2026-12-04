"""
Central data-loading module for the Netflix Content Intelligence Dashboard.

IMPORTANT CONTEXT: the cleaned CSVs produced by the notebook are "unnested" —
cast, country, and listed_in were exploded into one row per value. That means:
  - netflix_cleaned_data.csv has 201,991 rows but only 8,807 unique titles.
  - A single title can appear 100+ times (once per cast/country/genre combo).

This module exposes two views:
  - load_exploded_data()  -> full exploded rows. Use for genre / actor /
                             country / director breakdowns where you WANT
                             one row per value.
  - load_unique_titles()  -> one row per show_id. Use for KPI counts, ratings
                             distribution, runtime distribution, timelines --
                             anything counting TITLES, not combinations.

Placeholder values already present in the cleaned data (from the notebook's
null-handling) are normalized here so "Unknown director" / "Unknown actors"
don't get treated as real people in Top-N charts.
"""

from pathlib import Path
import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"

NETFLIX_FILE = DATA_DIR / "netflix_cleaned_data.csv"
MOVIES_FILE = DATA_DIR / "cleaned_movies_data.csv"
TVSHOWS_FILE = DATA_DIR / "cleaned_tvshows_data.csv"

UNKNOWN_DIRECTOR = "Unknown director"
UNKNOWN_CAST = "Unknown actors"
UNKNOWN_RATING = "Unknown"


@st.cache_data(show_spinner="Loading Netflix data...")
def load_exploded_data() -> pd.DataFrame:
    """Full unnested dataset (one row per cast/country/genre value)."""
    df = pd.read_csv(NETFLIX_FILE)
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
    df["month_added"] = df["date_added"].dt.month_name()
    df["weekday_added"] = df["date_added"].dt.day_name()
    return df


@st.cache_data(show_spinner=False)
def load_unique_titles() -> pd.DataFrame:
    """Deduplicated view: exactly one row per show_id/title."""
    df = load_exploded_data()
    return df.drop_duplicates(subset="show_id").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def load_movies_data() -> pd.DataFrame:
    """Movies-only cleaned data, including runtime_in_mins. Deduplicated."""
    df = pd.read_csv(MOVIES_FILE)
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
    return df.drop_duplicates(subset="show_id").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def load_tvshows_data() -> pd.DataFrame:
    """TV shows-only cleaned data, including no_of_seasons. Deduplicated."""
    df = pd.read_csv(TVSHOWS_FILE)
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
    return df.drop_duplicates(subset="show_id").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def get_filter_options() -> dict:
    """Distinct values for every sidebar filter, computed once and cached."""
    df = load_exploded_data()
    return {
        "type": sorted(df["type"].dropna().unique().tolist()),
        "country": sorted(
            c for c in df["country"].dropna().unique().tolist() if c != ""
        ),
        "genre": sorted(df["listed_in"].dropna().unique().tolist()),
        "director": sorted(
            d for d in df["director"].dropna().unique().tolist()
            if d != UNKNOWN_DIRECTOR
        ),
        "actor": sorted(
            a for a in df["cast"].dropna().unique().tolist()
            if a != UNKNOWN_CAST
        ),
        "rating": sorted(
            r for r in df["rating"].dropna().unique().tolist()
            if r != UNKNOWN_RATING
        ),
        "release_year_min": int(df["release_year"].min()),
        "release_year_max": int(df["release_year"].max()),
        "added_year_min": int(df["year_added"].min()),
        "added_year_max": int(df["year_added"].max()),
    }


@st.cache_data(show_spinner=False)
def get_runtime_bounds() -> tuple:
    df = load_movies_data()
    return int(df["runtime_in_mins"].min()), int(df["runtime_in_mins"].max())


@st.cache_data(show_spinner=False)
def get_seasons_bounds() -> tuple:
    df = load_tvshows_data()
    return int(df["no_of_seasons"].min()), int(df["no_of_seasons"].max())


def get_kpi_summary(unique_df: pd.DataFrame = None, exploded_df: pd.DataFrame = None) -> dict:
    """
    Headline KPI numbers. Accepts already-filtered frames (title/genre/country
    counts react to sidebar filters). Average runtime/seasons are always
    computed from the dedicated movies/tvshows files since runtime and season
    counts don't live in the combined exploded dataset.
    """
    unique_df = unique_df if unique_df is not None else load_unique_titles()
    exploded_df = exploded_df if exploded_df is not None else load_exploded_data()

    movies_full = load_movies_data()
    tv_full = load_tvshows_data()
    avg_runtime = round(movies_full["runtime_in_mins"].mean(), 1) if len(movies_full) else None
    avg_seasons = round(tv_full["no_of_seasons"].mean(), 1) if len(tv_full) else None

    return {
        "total_titles": unique_df["show_id"].nunique(),
        "total_movies": int((unique_df["type"] == "Movie").sum()),
        "total_tvshows": int((unique_df["type"] == "TV Show").sum()),
        "total_countries": exploded_df["country"].dropna().nunique(),
        "total_genres": exploded_df["listed_in"].dropna().nunique(),
        "total_directors": exploded_df.loc[
            exploded_df["director"] != UNKNOWN_DIRECTOR, "director"
        ].dropna().nunique(),
        "total_actors": exploded_df.loc[
            exploded_df["cast"] != UNKNOWN_CAST, "cast"
        ].dropna().nunique(),
        "avg_runtime": avg_runtime,
        "avg_seasons": avg_seasons,
        "latest_added": unique_df["date_added"].max(),
    }

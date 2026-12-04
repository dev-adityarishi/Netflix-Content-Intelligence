"""
Shared filtering logic. Every page calls apply_filters() with the current
sidebar selections (stored in st.session_state) so filtering behavior is
identical everywhere instead of being reimplemented per page.
"""

import pandas as pd


def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    """
    Apply sidebar filter selections to a dataframe (exploded or unique).
    Silently skips any filter whose column isn't present in df, so this
    works for both the full exploded dataset and the movies/tvshows-only
    frames.
    """
    out = df.copy()

    if filters.get("content_type") and "type" in out.columns:
        out = out[out["type"].isin(filters["content_type"])]

    if filters.get("country") and "country" in out.columns:
        out = out[out["country"].isin(filters["country"])]

    if filters.get("genre") and "listed_in" in out.columns:
        out = out[out["listed_in"].isin(filters["genre"])]

    if filters.get("director") and "director" in out.columns:
        out = out[out["director"].isin(filters["director"])]

    if filters.get("actor") and "cast" in out.columns:
        out = out[out["cast"].isin(filters["actor"])]

    if filters.get("rating") and "rating" in out.columns:
        out = out[out["rating"].isin(filters["rating"])]

    if filters.get("release_year") and "release_year" in out.columns:
        lo, hi = filters["release_year"]
        out = out[out["release_year"].between(lo, hi)]

    if filters.get("added_year") and "year_added" in out.columns:
        lo, hi = filters["added_year"]
        out = out[out["year_added"].between(lo, hi)]

    if filters.get("runtime") and "runtime_in_mins" in out.columns:
        lo, hi = filters["runtime"]
        out = out[out["runtime_in_mins"].between(lo, hi)]

    if filters.get("seasons") and "no_of_seasons" in out.columns:
        lo, hi = filters["seasons"]
        out = out[out["no_of_seasons"].between(lo, hi)]

    if filters.get("search_title") and "title" in out.columns:
        query = filters["search_title"].strip().lower()
        if query:
            out = out[out["title"].str.lower().str.contains(query, na=False)]

    return out


def dedup_titles(df: pd.DataFrame) -> pd.DataFrame:
    """Collapse an exploded frame back down to one row per show_id."""
    if "show_id" not in df.columns:
        return df
    return df.drop_duplicates(subset="show_id").reset_index(drop=True)


def top_n_by_titles(df: pd.DataFrame, column: str, n: int = 10, exclude: list | None = None) -> pd.DataFrame:
    """
    Count DISTINCT titles per category value (not raw exploded rows).
    Because the explode only ever produces one row per show_id+value pair,
    counting rows here already equals counting distinct titles, but we
    de-duplicate defensively in case of any residual duplicate rows.
    """
    exclude = exclude or []
    sub = df[~df[column].isin(exclude)] if exclude else df
    sub = sub.drop_duplicates(subset=["show_id", column])
    counts = (
        sub.groupby(column)["show_id"]
        .nunique()
        .sort_values(ascending=False)
        .head(n)
        .reset_index(name="count")
    )
    return counts

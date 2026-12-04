"""
SQL query engine for the dashboard's SQL Explorer page.

Uses DuckDB to run real SQL directly against the same pandas DataFrames the
rest of the dashboard uses (no separate database file, no data duplication —
DuckDB queries the in-memory frames directly). This is what actually
exercises the SQL skill listed on the resume, distinct from the pandas-only
analysis on every other page.

Safety: only SELECT / WITH statements are allowed. DuckDB's Python API only
ever touches the read-only pandas frames registered below, so even a
successful malicious statement (e.g. an attempted DDL/DML) has nothing
persistent to damage — but we still reject non-SELECT statements outright
so errors are clear and intentional rather than silently blocked.
"""

"""
SQL query engine for the dashboard's SQL Explorer page.

Uses DuckDB to run real SQL directly against the same cleaned data the rest
of the dashboard uses. This is what actually exercises the SQL skill listed
on the resume, distinct from the pandas-only analysis on every other page.

CRASH ISOLATION: this page accepts arbitrary user-typed SQL. Native database
engines can occasionally segfault on certain inputs/environments rather than
raising a clean Python exception (this is a known category of issue with
C-extension database engines under memory-constrained conditions). Because a
segfault can't be caught with try/except -- it kills the process outright --
every query runs in a separate worker process via ProcessPoolExecutor. If a
query ever crashes the engine, only that worker dies; the main Streamlit
process (and the rest of the dashboard) keeps running, and the crash surfaces
to the user as a normal error message instead of the whole app going down.

Safety: only SELECT / WITH statements are allowed.
"""

from concurrent.futures import ProcessPoolExecutor, BrokenExecutor
import duckdb
import pandas as pd
import streamlit as st

from utils.loader import NETFLIX_FILE, MOVIES_FILE, TVSHOWS_FILE

ALLOWED_STARTS = ("select", "with")
QUERY_TIMEOUT_SECONDS = 15


class UnsafeQueryError(Exception):
    """Raised when a query is anything other than a read-only SELECT/CTE."""


class QueryEngineCrashError(Exception):
    """Raised when the isolated worker process crashed while running a query."""


def _validate(sql: str) -> None:
    cleaned = sql.strip().lower().lstrip("(")
    if not cleaned.startswith(ALLOWED_STARTS):
        raise UnsafeQueryError(
            "Only SELECT statements are allowed in the SQL Explorer "
            "(queries starting with SELECT or WITH)."
        )


def _worker_run(sql: str) -> pd.DataFrame:
    """
    Runs entirely inside the isolated worker process: builds its own DuckDB
    connection from the CSVs directly (no Streamlit dependency here, since
    this code executes in a separate process, not the Streamlit runtime),
    executes the query, and returns a plain DataFrame back to the parent.
    """
    con = duckdb.connect(database=":memory:")
    con.register("netflix", pd.read_csv(NETFLIX_FILE))
    con.register("movies", pd.read_csv(MOVIES_FILE))
    con.register("tvshows", pd.read_csv(TVSHOWS_FILE))
    return con.execute(sql).df()


@st.cache_resource(show_spinner=False)
def _get_executor() -> ProcessPoolExecutor:
    """One persistent single-worker process pool per session."""
    return ProcessPoolExecutor(max_workers=1)


def run_query(sql: str) -> pd.DataFrame:
    """
    Execute a read-only SQL query in an isolated worker process and return
    the result as a DataFrame.

    Raises:
        UnsafeQueryError    -- query isn't a SELECT/WITH statement.
        QueryEngineCrashError -- the worker process crashed (e.g. native
            engine fault) or the query ran longer than QUERY_TIMEOUT_SECONDS.
        Exception           -- DuckDB's own errors (syntax errors, unknown
            columns, etc.) are re-raised as-is so the caller can display them.
    """
    _validate(sql)
    executor = _get_executor()
    future = executor.submit(_worker_run, sql)
    try:
        return future.result(timeout=QUERY_TIMEOUT_SECONDS)
    except BrokenExecutor:
        # The worker process died (crashed). Replace the pool so the next
        # query gets a fresh, healthy worker instead of reusing a dead one.
        st.cache_resource.clear()
        raise QueryEngineCrashError(
            "The query engine crashed while running this query. This can happen with "
            "very complex or malformed queries. Please simplify the query and try again."
        )
    except TimeoutError:
        raise QueryEngineCrashError(
            f"Query timed out after {QUERY_TIMEOUT_SECONDS} seconds. Try adding a LIMIT "
            "clause or simplifying the query."
        )


EXAMPLE_QUERIES = {
    "Top 10 genres by title count": """
        SELECT listed_in AS genre, COUNT(DISTINCT show_id) AS title_count
        FROM netflix
        GROUP BY listed_in
        ORDER BY title_count DESC
        LIMIT 10;
    """.strip(),
    "Movies vs TV Shows added per year": """
        SELECT year_added, type, COUNT(DISTINCT show_id) AS title_count
        FROM netflix
        GROUP BY year_added, type
        ORDER BY year_added;
    """.strip(),
    "Top 10 countries by content volume": """
        SELECT country, COUNT(DISTINCT show_id) AS title_count
        FROM netflix
        WHERE country IS NOT NULL
        GROUP BY country
        ORDER BY title_count DESC
        LIMIT 10;
    """.strip(),
    "Average movie runtime by release year (last 15 yrs)": """
        SELECT release_year, ROUND(AVG(runtime_in_mins), 1) AS avg_runtime_mins
        FROM movies
        WHERE release_year >= (SELECT MAX(release_year) - 15 FROM movies)
        GROUP BY release_year
        ORDER BY release_year;
    """.strip(),
    "TV shows with the most seasons": """
        SELECT title, no_of_seasons
        FROM tvshows
        ORDER BY no_of_seasons DESC
        LIMIT 10;
    """.strip(),
    "Rating distribution by content type": """
        SELECT type, rating, COUNT(DISTINCT show_id) AS title_count
        FROM netflix
        GROUP BY type, rating
        ORDER BY type, title_count DESC;
    """.strip(),
}

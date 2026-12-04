from pathlib import Path
import streamlit as st

from components.sidebar import render_sidebar
from components.charts import bar_chart
from components.tables import render_table
from utils.sql_engine import run_query, EXAMPLE_QUERIES, UnsafeQueryError, QueryEngineCrashError

st.set_page_config(page_title="SQL Explorer", page_icon="🗄️", layout="wide")
CSS_PATH = Path(__file__).parent.parent / "assets" / "css.css"
st.markdown(f"<style>{CSS_PATH.read_text()}</style>", unsafe_allow_html=True)

# Sidebar filters aren't applied here on purpose: the SQL Explorer runs
# directly against the full underlying tables so queries stay reusable and
# predictable (results always reflect the whole dataset, not the current
# sidebar selection). The filter widgets still render for nav consistency.
render_sidebar()

st.title("🗄️ SQL Explorer")
st.caption(
    "Run real SQL directly against the cleaned Netflix dataset via an in-memory DuckDB engine. "
    "Available tables: `netflix` (full exploded data), `movies`, `tvshows`."
)

if "sql_query" not in st.session_state:
    st.session_state["sql_query"] = EXAMPLE_QUERIES["Top 10 genres by title count"]

st.markdown('<div class="section-title">📚 Example Queries</div>', unsafe_allow_html=True)
example_cols = st.columns(3)
for i, name in enumerate(EXAMPLE_QUERIES):
    with example_cols[i % 3]:
        if st.button(name, use_container_width=True, key=f"example_{i}"):
            st.session_state["sql_query"] = EXAMPLE_QUERIES[name]

st.markdown('<div class="section-title">✍️ Query Editor</div>', unsafe_allow_html=True)
query = st.text_area(
    "SQL query (SELECT only)",
    value=st.session_state["sql_query"],
    height=180,
    key="sql_editor",
    label_visibility="collapsed",
)

run_col, _ = st.columns([1, 5])
with run_col:
    run_clicked = st.button("▶ Run Query", type="primary", use_container_width=True)

if run_clicked:
    try:
        result_df = run_query(query)
        st.session_state["sql_result"] = result_df
        st.session_state["sql_error"] = None
    except UnsafeQueryError as e:
        st.session_state["sql_result"] = None
        st.session_state["sql_error"] = str(e)
    except QueryEngineCrashError as e:
        st.session_state["sql_result"] = None
        st.session_state["sql_error"] = f"⚠️ {e}"
    except Exception as e:  # DuckDB syntax/runtime errors, unknown columns, etc.
        st.session_state["sql_result"] = None
        st.session_state["sql_error"] = f"Query failed: {e}"

if st.session_state.get("sql_error"):
    st.error(st.session_state["sql_error"])

result_df = st.session_state.get("sql_result")
if result_df is not None:
    st.markdown('<div class="section-title">📊 Results</div>', unsafe_allow_html=True)
    st.caption(f"{len(result_df):,} rows returned")
    render_table(result_df, key="sql_results_table", download_name="sql_query_result.csv")

    numeric_cols = result_df.select_dtypes(include="number").columns.tolist()
    text_cols = result_df.select_dtypes(exclude="number").columns.tolist()
    if numeric_cols and text_cols and len(result_df) <= 50:
        st.markdown('<div class="section-title">📈 Quick Chart</div>', unsafe_allow_html=True)
        st.plotly_chart(
            bar_chart(result_df, text_cols[0], numeric_cols[0], "Result Preview"),
            use_container_width=True,
        )
else:
    st.info("Pick an example query above or write your own, then click **Run Query**.")

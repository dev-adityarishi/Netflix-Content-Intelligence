"""Reusable interactive table with a CSV download button."""

import streamlit as st
from utils.helpers import to_csv_bytes


def render_table(df, key: str, height: int = 380, download_name: str = "data.csv"):
    st.dataframe(df, use_container_width=True, height=height, hide_index=True, key=key)
    st.download_button(
        "⬇ Download CSV",
        data=to_csv_bytes(df),
        file_name=download_name,
        mime="text/csv",
        key=f"{key}_download",
        use_container_width=False,
    )

"""
pages/2_Data_Explorer.py
-------------------------
Dataset summary, missing-value report, descriptive statistics, and a
searchable raw-data table with CSV export.
"""

import streamlit as st

from utils.icons import icon_heading
from utils.load_data import get_dataset, get_dataset_summary
from utils.preprocessing import get_missing_value_summary
from utils.ui import download_csv_button, inject_theme

st.set_page_config(page_title="Data Explorer | Sales Analytics", page_icon=None, layout="wide")
inject_theme()

st.markdown(icon_heading("search", "Data Explorer", tag="h1", size=28), unsafe_allow_html=True)
st.caption("Inspect the cleaned dataset: structure, missing values, statistics, and raw records.")

df = get_dataset()
if df is None:
    st.stop()

summary = get_dataset_summary(df)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Rows", f"{summary['rows']:,}")
c2.metric("Columns", summary["columns"])
c3.metric("Memory Usage", f"{summary['memory_mb']} MB")
c4.metric("Missing Cells", f"{summary['missing_cells']:,}")

st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs(
    ["Dataset Summary", "Missing Values", "Descriptive Statistics", "Raw Data & Search"]
)

with tab1:
    st.subheader("Column Overview")
    dtype_df = df.dtypes.astype(str).reset_index()
    dtype_df.columns = ["Column", "Dtype"]
    dtype_df["Unique Values"] = [df[c].nunique() for c in df.columns]
    st.dataframe(dtype_df, use_container_width=True, hide_index=True)

with tab2:
    st.subheader("Missing Value Summary")
    missing_summary = get_missing_value_summary(df)
    if missing_summary.empty:
        st.success("No missing values remain after the cleaning pipeline.")
    else:
        st.dataframe(missing_summary, use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Descriptive Statistics (Numeric Columns)")
    numeric_df = df.select_dtypes(include="number")
    st.dataframe(numeric_df.describe().T.round(2), use_container_width=True)

with tab4:
    st.subheader("Search & Browse Raw Data")
    search_term = st.text_input("Search across Product, Customer, or Order columns", "")

    display_df = df.copy()
    if search_term:
        text_cols = [c for c in ["Product Name", "Customer Name", "Order ID", "Category", "Sub-Category"]
                     if c in display_df.columns]
        mask = False
        for col in text_cols:
            mask = mask | display_df[col].astype(str).str.contains(search_term, case=False, na=False)
        display_df = display_df[mask]

    st.caption(f"Showing {len(display_df):,} of {len(df):,} rows")
    st.dataframe(display_df, use_container_width=True, height=420)

    download_csv_button(display_df, "dataset_export.csv", "Download this view as CSV")

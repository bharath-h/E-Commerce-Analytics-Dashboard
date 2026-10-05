"""
app.py
------
Entry point for the E-Commerce Sales Analytics Dashboard (Streamlit multipage app).

This page handles:
  - Global page config (dark theme, wide layout)
  - Dataset loading (default CSV or user upload), stored in st.session_state
  - A welcome overview with quick KPIs and navigation shortcuts to each page

All analytical pages live in pages/ and read the same dataset via
utils.load_data.get_dataset(), which reuses st.session_state["uploaded_file"]
if the user has uploaded a custom CSV here.
"""

import os

import streamlit as st

from utils.icons import icon, icon_heading, icon_label
from utils.load_data import get_dataset, get_dataset_summary
from utils.ui import inject_theme, render_kpi_row

logo_path = os.path.join(os.path.dirname(__file__), "assets", "logo.png")

st.set_page_config(
    page_title="E-Commerce Sales Analytics Dashboard",
    page_icon=logo_path if os.path.exists(logo_path) else None,
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

# --- Sidebar: logo + dataset source ----------------------------------------
if os.path.exists(logo_path):
    st.sidebar.image(logo_path, width=80)

st.sidebar.markdown(icon_heading("logo", "Sales Analytics", tag="h3", size=20), unsafe_allow_html=True)
st.sidebar.caption("E-Commerce Portfolio Dashboard")
st.sidebar.markdown("---")

st.sidebar.markdown(icon_label("database", "Dataset"), unsafe_allow_html=True)
uploaded = st.sidebar.file_uploader(
    "Upload a replacement CSV (optional)",
    type=["csv"],
    help="Must follow the same schema as the Sample Superstore dataset. "
         "Leave empty to use the bundled sample dataset.",
)
if uploaded is not None:
    st.session_state["uploaded_file"] = uploaded
    st.sidebar.success(f"Using uploaded file: {uploaded.name}")
elif "uploaded_file" in st.session_state:
    st.sidebar.info(f"Using uploaded file: {st.session_state['uploaded_file'].name}")
    if st.sidebar.button("Reset to sample dataset", use_container_width=True):
        del st.session_state["uploaded_file"]
        st.rerun()
else:
    st.sidebar.caption("Using bundled `data/SampleSuperstore.csv`")

st.sidebar.markdown("---")
st.sidebar.caption("Navigate using the pages above")

# --- Main content ------------------------------------------------------------
st.markdown(icon_heading("dashboard", "E-Commerce Sales Analytics Dashboard", tag="h1", size=30),
            unsafe_allow_html=True)
st.caption("A complete data analytics portfolio project — sales, customer, and product insights "
           "with forecasting, powered by Streamlit + Plotly + scikit-learn.")

df = get_dataset()

if df is None:
    st.warning(
        "No dataset is currently loaded. Add a CSV to `data/SampleSuperstore.csv`, "
        "or upload one from the sidebar, to get started."
    )
    st.stop()

st.success(f"Dataset loaded successfully — {len(df):,} cleaned rows ready for analysis.")

st.markdown("### Overview")
render_kpi_row(df)

st.markdown("---")

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown(icon_heading("compass", "Explore the Dashboard", tag="h3", size=20), unsafe_allow_html=True)
    nav_items = [
        ("dashboard", "Dashboard", "KPIs, filters, and the full chart overview"),
        ("search", "Data Explorer", "dataset summary, missing values, descriptive stats, raw data"),
        ("rupee-sign", "Sales Analysis", "trends, category & regional breakdowns, top/bottom products"),
        ("users", "Customer Analysis", "top customers, lifetime value, repeat customers, segments"),
        ("package", "Product Analysis", "best sellers, least sellers, most profitable, loss-making products"),
        ("activity", "Forecasting", "Linear Regression / Random Forest sales forecasts with evaluation metrics"),
    ]
    nav_html = ""
    for icon_name, name, desc in nav_items:
        nav_html += (
            f'<div style="display:flex;gap:10px;align-items:flex-start;margin-bottom:10px;">'
            f'<div style="margin-top:2px;">{icon(icon_name, size=17, color="#A29BFE")}</div>'
            f'<div><b>{name}</b> — {desc}</div></div>'
        )
    st.markdown(nav_html, unsafe_allow_html=True)
    st.caption("Use the sidebar page navigation above to jump into any section.")

with col2:
    st.markdown(icon_heading("info", "Dataset Snapshot", tag="h3", size=20), unsafe_allow_html=True)
    summary = get_dataset_summary(df)
    st.metric("Rows", f"{summary['rows']:,}")
    st.metric("Columns", summary["columns"])
    st.metric("Memory Usage", f"{summary['memory_mb']} MB")
    st.metric("Duplicate Rows Removed", "See Data Explorer")

st.markdown("---")
st.caption(
    "Built as a Data Analyst portfolio project. Replace `data/SampleSuperstore.csv` with any "
    "similarly-structured CSV (or upload one in the sidebar) — no code changes required."
)

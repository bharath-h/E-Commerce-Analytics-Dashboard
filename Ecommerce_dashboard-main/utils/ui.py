"""
utils/ui.py
-----------
Shared UI building blocks: dark theme CSS injection, KPI metric cards,
and the sidebar filter panel used consistently across every page.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.icons import icon, icon_label

DARK_CSS = """
<style>
    /* Overall app background */
    .stApp {
        background: radial-gradient(circle at top left, #1a1a2e 0%, #16161f 45%, #0f0f17 100%);
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #14141f;
        border-right: 1px solid rgba(255,255,255,0.06);
    }

    /* Headings */
    h1, h2, h3 {
        color: #F1F1F5 !important;
        font-family: 'Segoe UI', 'Helvetica Neue', sans-serif;
    }
    p, span, label, div {
        font-family: 'Segoe UI', 'Helvetica Neue', sans-serif;
    }

    /* KPI card */
    .kpi-card {
        background: linear-gradient(145deg, #1e1e2f, #17171f);
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 4px 18px rgba(0,0,0,0.35);
        text-align: left;
    }
    .kpi-icon {
        width: 40px; height: 40px;
        display: flex; align-items: center; justify-content: center;
        border-radius: 10px;
        background: rgba(108, 92, 231, 0.15);
        color: #A29BFE;
        margin-bottom: 10px;
    }
    .kpi-label {
        font-size: 13px;
        color: #9A9AB0;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 4px;
    }
    .kpi-value {
        font-size: 26px;
        font-weight: 700;
        color: #FFFFFF;
    }
    .kpi-sub { font-size: 12px; color: #6C6C82; margin-top: 4px; }

    /* Rounded containers for charts */
    div[data-testid="stPlotlyChart"] {
        background: rgba(255,255,255,0.02);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 16px;
        padding: 10px;
    }

    /* Buttons */
    .stButton>button, .stDownloadButton>button {
        border-radius: 10px;
        border: 1px solid rgba(108, 92, 231, 0.5);
        background: linear-gradient(135deg, #6C5CE7, #5b4bd1);
        color: white;
        font-weight: 600;
    }
    .stButton>button:hover, .stDownloadButton>button:hover {
        border-color: #6C5CE7;
        background: linear-gradient(135deg, #7c6cf7, #6C5CE7);
        color: white;
    }

    /* Dataframe */
    div[data-testid="stDataFrame"] {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.06);
    }

    /* Metric widget spacing */
    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.02);
        border-radius: 12px;
        padding: 10px 14px;
        border: 1px solid rgba(255,255,255,0.06);
    }
</style>
"""


def inject_theme() -> None:
    """Inject the shared dark-mode CSS. Call once at the top of every page."""
    st.markdown(DARK_CSS, unsafe_allow_html=True)


def kpi_card(col, icon_name: str, label: str, value: str, sub: str = "") -> None:
    """Render a single styled KPI card (with an inline SVG icon) inside a given st.columns() slot."""
    with col:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-icon">{icon(icon_name, size=20)}</div>
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
                <div class="kpi-sub">{sub}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_kpi_row(df: pd.DataFrame) -> None:
    """Render the standard 5-KPI row used on the Home Dashboard."""
    total_sales = df["Sales"].sum()
    total_profit = df["Profit"].sum()
    total_orders = df["Order ID"].nunique() if "Order ID" in df.columns else len(df)
    total_customers = df["Customer ID"].nunique() if "Customer ID" in df.columns else 0
    avg_order_value = total_sales / total_orders if total_orders else 0

    cols = st.columns(5)
    kpi_card(cols[0], "rupee-sign", "Total Sales", f"₹{total_sales:,.0f}")
    kpi_card(cols[1], "trending-up", "Total Profit", f"₹{total_profit:,.0f}")
    kpi_card(cols[2], "package", "Total Orders", f"{total_orders:,}")
    kpi_card(cols[3], "users", "Total Customers", f"{total_customers:,}")
    kpi_card(cols[4], "shopping-cart", "Avg Order Value", f"₹{avg_order_value:,.2f}")


def sidebar_filters(df: pd.DataFrame) -> dict:
    """
    Render the standard sidebar filter panel (Year / Region / State / Category /
    Sub-Category / Segment) and return the selected values as a dict, ready to
    pass into utils.preprocessing.apply_filters(**result).
    """
    st.sidebar.markdown(icon_label("filter", "Filters"), unsafe_allow_html=True)

    def _multiselect(label, col):
        if col not in df.columns:
            return []
        options = sorted(df[col].dropna().unique().tolist())
        return st.sidebar.multiselect(label, options, default=[], key=f"filter_{col}")

    years = _multiselect("Year", "Year")
    regions = _multiselect("Region", "Region")
    states = _multiselect("State", "State")
    categories = _multiselect("Category", "Category")
    sub_categories = _multiselect("Sub-Category", "Sub-Category")
    segments = _multiselect("Customer Segment", "Segment")

    if st.sidebar.button("Reset Filters", use_container_width=True):
        for col in ("Year", "Region", "State", "Category", "Sub-Category", "Segment"):
            st.session_state.pop(f"filter_{col}", None)
        st.rerun()

    return {
        "years": years,
        "regions": regions,
        "states": states,
        "categories": categories,
        "sub_categories": sub_categories,
        "segments": segments,
    }


def download_csv_button(df: pd.DataFrame, filename: str, label: str = "Download filtered data as CSV") -> None:
    """Render a download button for the given dataframe as CSV, with an icon indicator above it."""
    st.markdown(icon_label("download", "Export", size=14), unsafe_allow_html=True)
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button(label, data=csv_bytes, file_name=filename, mime="text/csv", use_container_width=True)

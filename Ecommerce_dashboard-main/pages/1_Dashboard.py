"""
pages/1_Dashboard.py
---------------------
Home Dashboard: KPI cards, sidebar filters, and the full overview chart grid.
"""

import streamlit as st

from utils.charts import (
    bar_by_category,
    correlation_heatmap,
    donut_chart,
    monthly_trend_chart,
    region_sales_map_bar,
    shipping_mode_chart,
)
from utils.icons import icon_heading
from utils.load_data import get_dataset
from utils.preprocessing import apply_filters
from utils.ui import download_csv_button, inject_theme, render_kpi_row, sidebar_filters

st.set_page_config(page_title="Dashboard | Sales Analytics", page_icon=None, layout="wide")
inject_theme()

st.markdown(icon_heading("dashboard", "Home Dashboard", tag="h1", size=28), unsafe_allow_html=True)
st.caption("High-level KPIs and business overview across the full dataset.")

df = get_dataset()
if df is None:
    st.stop()

filters = sidebar_filters(df)
filtered = apply_filters(df, **filters)

if filtered.empty:
    st.warning("No data matches the selected filters. Try widening your selection.")
    st.stop()

st.caption(f"Showing **{len(filtered):,}** of {len(df):,} records based on current filters.")

render_kpi_row(filtered)

st.markdown("---")

# --- Trend charts ---
c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(monthly_trend_chart(filtered, "Sales", "Monthly Sales Trend"), use_container_width=True)
with c2:
    st.plotly_chart(monthly_trend_chart(filtered, "Profit", "Monthly Profit Trend"), use_container_width=True)

# --- Category breakdowns ---
c1, c2, c3 = st.columns(3)
with c1:
    st.plotly_chart(bar_by_category(filtered, "Category", "Sales", "Sales by Category"), use_container_width=True)
with c2:
    st.plotly_chart(bar_by_category(filtered, "Sub-Category", "Sales", "Sales by Sub-Category", top_n=10),
                     use_container_width=True)
with c3:
    st.plotly_chart(bar_by_category(filtered, "Category", "Profit", "Profit by Category"), use_container_width=True)

# --- Geography ---
c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(region_sales_map_bar(filtered), use_container_width=True)
with c2:
    st.plotly_chart(bar_by_category(filtered, "State", "Sales", "State-wise Sales", top_n=10),
                     use_container_width=True)

# --- Top / bottom products ---
c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(
        bar_by_category(filtered, "Product Name", "Sales", "Top 10 Products", top_n=10),
        use_container_width=True,
    )
with c2:
    st.plotly_chart(
        bar_by_category(filtered, "Product Name", "Sales", "Bottom 10 Products", top_n=10, ascending=True),
        use_container_width=True,
    )

# --- Segments & shipping ---
c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(donut_chart(filtered, "Segment", "Sales", "Customer Segment Analysis"),
                     use_container_width=True)
with c2:
    st.plotly_chart(shipping_mode_chart(filtered), use_container_width=True)

# --- Correlation heatmap ---
numeric_cols = [c for c in ["Sales", "Profit", "Quantity", "Discount", "Profit Margin", "Shipping Days"]
                if c in filtered.columns]
st.plotly_chart(correlation_heatmap(filtered, numeric_cols), use_container_width=True)

st.markdown("---")
download_csv_button(filtered, "filtered_sales_data.csv")

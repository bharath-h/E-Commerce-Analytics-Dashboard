"""
pages/3_Sales_Analysis.py
---------------------------
Deeper sales-focused analysis: trends, category/region breakdowns, discount
impact, and top/bottom performing products.
"""

import streamlit as st

from utils.charts import bar_by_category, monthly_trend_chart, scatter_chart
from utils.icons import icon_heading
from utils.load_data import get_dataset
from utils.preprocessing import apply_filters
from utils.ui import download_csv_button, inject_theme, sidebar_filters

st.set_page_config(page_title="Sales Analysis | Sales Analytics", page_icon=None, layout="wide")
inject_theme()

st.markdown(icon_heading("rupee-sign", "Sales Analysis", tag="h1", size=28), unsafe_allow_html=True)
st.caption("Trends, breakdowns, and the relationship between discounting and profitability.")

df = get_dataset()
if df is None:
    st.stop()

filters = sidebar_filters(df)
filtered = apply_filters(df, **filters)

if filtered.empty:
    st.warning("No data matches the selected filters. Try widening your selection.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Sales", f"₹{filtered['Sales'].sum():,.0f}")
k2.metric("Total Profit", f"₹{filtered['Profit'].sum():,.0f}")
k3.metric("Avg Discount", f"{filtered['Discount'].mean() * 100:.1f}%")
k4.metric("Avg Profit Margin", f"{filtered['Profit Margin'].mean():.1f}%")

st.markdown("---")

st.plotly_chart(monthly_trend_chart(filtered, "Sales", "Monthly Sales Trend"), use_container_width=True)

c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(bar_by_category(filtered, "Category", "Sales", "Sales by Category"), use_container_width=True)
with c2:
    st.plotly_chart(bar_by_category(filtered, "Sub-Category", "Sales", "Sales by Sub-Category", top_n=15),
                     use_container_width=True)

st.markdown("### Discount vs. Profit Relationship")
st.caption("Each point is an order — useful for spotting where heavy discounting erodes profit.")
st.plotly_chart(
    scatter_chart(filtered, x="Discount", y="Profit", color="Category", title="Discount vs. Profit by Category"),
    use_container_width=True,
)

c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(
        bar_by_category(filtered, "Product Name", "Sales", "Top 10 Products by Sales", top_n=10),
        use_container_width=True,
    )
with c2:
    st.plotly_chart(
        bar_by_category(filtered, "Product Name", "Sales", "Bottom 10 Products by Sales", top_n=10, ascending=True),
        use_container_width=True,
    )

st.markdown("---")
download_csv_button(filtered, "sales_analysis_filtered.csv")

"""
pages/4_Customer_Analysis.py
-------------------------------
Customer-centric analytics: top customers, customer lifetime value,
repeat-customer rate, segment breakdown, and a customer search tool.
"""

import streamlit as st

from utils.charts import bar_by_category, donut_chart
from utils.icons import icon_heading
from utils.load_data import get_dataset
from utils.preprocessing import apply_filters
from utils.ui import download_csv_button, inject_theme, sidebar_filters

st.set_page_config(page_title="Customer Analysis | Sales Analytics", page_icon=None, layout="wide")
inject_theme()

st.markdown(icon_heading("users", "Customer Analysis", tag="h1", size=28), unsafe_allow_html=True)
st.caption("Who your best customers are, how much they're worth, and how loyal they are.")

df = get_dataset()
if df is None:
    st.stop()

filters = sidebar_filters(df)
filtered = apply_filters(df, **filters)

if filtered.empty:
    st.warning("No data matches the selected filters. Try widening your selection.")
    st.stop()

# --- Customer-level aggregation (Customer Lifetime Value = total historical Sales) ---
customer_agg = (
    filtered.groupby(["Customer ID", "Customer Name"], as_index=False)
    .agg(
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Profit", "sum"),
        Orders=("Order ID", "nunique"),
    )
    .rename(columns={"Total_Sales": "Customer Lifetime Value", "Total_Profit": "Total Profit"})
    .sort_values("Customer Lifetime Value", ascending=False)
)

repeat_customers = customer_agg[customer_agg["Orders"] > 1]
repeat_rate = (len(repeat_customers) / len(customer_agg) * 100) if len(customer_agg) else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Unique Customers", f"{len(customer_agg):,}")
k2.metric("Repeat Customers", f"{len(repeat_customers):,}")
k3.metric("Repeat Customer Rate", f"{repeat_rate:.1f}%")
k4.metric("Avg Customer LTV", f"₹{customer_agg['Customer Lifetime Value'].mean():,.0f}")

st.markdown("---")

c1, c2 = st.columns(2)
with c1:
    st.markdown(icon_heading("award", "Top 10 Customers by Lifetime Value", tag="h3", size=18),
                unsafe_allow_html=True)
    top_customers = customer_agg.head(10)
    st.dataframe(top_customers, use_container_width=True, hide_index=True)
with c2:
    st.plotly_chart(donut_chart(filtered, "Segment", "Sales", "Sales by Customer Segment"),
                     use_container_width=True)

st.plotly_chart(
    bar_by_category(customer_agg.rename(columns={"Customer Name": "Customer"}),
                     "Customer", "Customer Lifetime Value", "Top 10 Customers (LTV)", top_n=10),
    use_container_width=True,
)

st.markdown("---")
st.markdown(icon_heading("search", "Customer Search", tag="h3", size=18), unsafe_allow_html=True)
search_term = st.text_input("Search by customer name or ID", "")

results = customer_agg
if search_term:
    results = customer_agg[
        customer_agg["Customer Name"].str.contains(search_term, case=False, na=False)
        | customer_agg["Customer ID"].str.contains(search_term, case=False, na=False)
    ]

st.caption(f"Showing {len(results):,} of {len(customer_agg):,} customers")
st.dataframe(results, use_container_width=True, height=380, hide_index=True)

download_csv_button(customer_agg, "customer_analysis.csv", "Download customer summary as CSV")

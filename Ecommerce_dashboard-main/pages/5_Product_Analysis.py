"""
pages/5_Product_Analysis.py
------------------------------
Product-centric analytics: best/least selling products, most profitable
products, loss-making products, and a product search tool.
"""

import streamlit as st

from utils.charts import bar_by_category
from utils.icons import icon_heading
from utils.load_data import get_dataset
from utils.preprocessing import apply_filters
from utils.ui import download_csv_button, inject_theme, sidebar_filters

st.set_page_config(page_title="Product Analysis | Sales Analytics", page_icon=None, layout="wide")
inject_theme()

st.markdown(icon_heading("package", "Product Analysis", tag="h1", size=28), unsafe_allow_html=True)
st.caption("Best sellers, underperformers, and where profit is being made — or lost.")

df = get_dataset()
if df is None:
    st.stop()

filters = sidebar_filters(df)
filtered = apply_filters(df, **filters)

if filtered.empty:
    st.warning("No data matches the selected filters. Try widening your selection.")
    st.stop()

product_agg = (
    filtered.groupby(["Product ID", "Product Name", "Category", "Sub-Category"], as_index=False)
    .agg(
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Profit", "sum"),
        Units_Sold=("Quantity", "sum"),
    )
    .rename(columns={"Total_Sales": "Total Sales", "Total_Profit": "Total Profit", "Units_Sold": "Units Sold"})
)
product_agg["Profit Margin %"] = (
    (product_agg["Total Profit"] / product_agg["Total Sales"].replace(0, 1)) * 100
).round(2)

loss_making = product_agg[product_agg["Total Profit"] < 0].sort_values("Total Profit")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Unique Products", f"{len(product_agg):,}")
k2.metric("Loss-Making Products", f"{len(loss_making):,}")
k3.metric("Best Product Profit", f"₹{product_agg['Total Profit'].max():,.0f}")
k4.metric("Worst Product Profit", f"₹{product_agg['Total Profit'].min():,.0f}")

st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs(
    ["Best Selling", "Least Selling", "Most Profitable", "Loss Making"]
)

with tab1:
    best_selling = product_agg.sort_values("Total Sales", ascending=False).head(10)
    st.plotly_chart(
        bar_by_category(best_selling, "Product Name", "Total Sales", "Best Selling Products", top_n=10),
        use_container_width=True,
    )
    st.dataframe(best_selling, use_container_width=True, hide_index=True)

with tab2:
    least_selling = product_agg.sort_values("Total Sales", ascending=True).head(10)
    st.plotly_chart(
        bar_by_category(least_selling, "Product Name", "Total Sales", "Least Selling Products",
                         top_n=10, ascending=True),
        use_container_width=True,
    )
    st.dataframe(least_selling, use_container_width=True, hide_index=True)

with tab3:
    most_profitable = product_agg.sort_values("Total Profit", ascending=False).head(10)
    st.plotly_chart(
        bar_by_category(most_profitable, "Product Name", "Total Profit", "Most Profitable Products", top_n=10),
        use_container_width=True,
    )
    st.dataframe(most_profitable, use_container_width=True, hide_index=True)

with tab4:
    if loss_making.empty:
        st.success("No loss-making products in the current filter selection.")
    else:
        st.plotly_chart(
            bar_by_category(loss_making, "Product Name", "Total Profit", "Loss Making Products",
                             top_n=10, ascending=True),
            use_container_width=True,
        )
        st.dataframe(loss_making, use_container_width=True, hide_index=True)

st.markdown("---")
st.markdown(icon_heading("search", "Product Search", tag="h3", size=18), unsafe_allow_html=True)
search_term = st.text_input("Search by product name or ID", "")

results = product_agg
if search_term:
    results = product_agg[
        product_agg["Product Name"].str.contains(search_term, case=False, na=False)
        | product_agg["Product ID"].str.contains(search_term, case=False, na=False)
    ]

st.caption(f"Showing {len(results):,} of {len(product_agg):,} products")
st.dataframe(results.sort_values("Total Sales", ascending=False), use_container_width=True, height=380,
             hide_index=True)

download_csv_button(product_agg, "product_analysis.csv", "Download product summary as CSV")

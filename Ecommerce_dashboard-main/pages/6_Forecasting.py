"""
pages/6_Forecasting.py
------------------------
Monthly sales forecasting using Linear Regression or Random Forest,
with holdout evaluation metrics (MAE, RMSE, R2) and a forward forecast.
"""

import streamlit as st

from utils.charts import forecast_chart
from utils.forecasting import build_monthly_series, train_and_forecast
from utils.icons import icon_heading
from utils.load_data import get_dataset
from utils.ui import download_csv_button, inject_theme

st.set_page_config(page_title="Forecasting | Sales Analytics", page_icon=None, layout="wide")
inject_theme()

st.markdown(icon_heading("activity", "Sales Forecasting", tag="h1", size=28), unsafe_allow_html=True)
st.caption("Project future monthly sales using a simple, explainable regression model.")

df = get_dataset()
if df is None:
    st.stop()

st.sidebar.markdown("### Forecast Settings")
model_type = st.sidebar.selectbox("Model", ["Random Forest", "Linear Regression"])
horizon = st.sidebar.slider("Months to forecast", min_value=1, max_value=12, value=6)
test_size = st.sidebar.slider("Holdout size (for evaluation)", min_value=0.1, max_value=0.4, value=0.2, step=0.05)

monthly = build_monthly_series(df)

if len(monthly) < 6:
    st.error(
        "Not enough monthly history to train a forecasting model "
        "(need at least 6 months of order data)."
    )
    st.stop()

with st.spinner("Training model and generating forecast..."):
    try:
        result = train_and_forecast(monthly, model_type=model_type, forecast_horizon=horizon, test_size=test_size)
    except Exception as exc:  # noqa: BLE001 - surface any modeling error clearly to the user
        st.error(f"Forecasting failed: {exc}")
        st.stop()

metrics = result["metrics"]
k1, k2, k3 = st.columns(3)
k1.metric("MAE", f"₹{metrics['MAE']:,.2f}", help="Mean Absolute Error — average ₹ prediction error")
k2.metric("RMSE", f"₹{metrics['RMSE']:,.2f}", help="Root Mean Squared Error — penalizes larger misses more")
k3.metric("R2 Score", f"{metrics['R2']:.3f}" if metrics['R2'] == metrics['R2'] else "N/A",
          help="Proportion of variance explained by the model (closer to 1 is better)")

st.markdown("---")

st.plotly_chart(
    forecast_chart(result["history"], result["forecast"]),
    use_container_width=True,
)

c1, c2 = st.columns(2)
with c1:
    st.markdown("### Historical Fit")
    st.dataframe(
        result["history"][["Year-Month", "Sales", "Predicted Sales"]].round(2),
        use_container_width=True, height=320, hide_index=True,
    )
with c2:
    st.markdown(f"### {horizon}-Month Forecast")
    forecast_display = result["forecast"][["Year-Month", "Predicted Sales"]].round(2)
    st.dataframe(forecast_display, use_container_width=True, height=320, hide_index=True)

st.markdown("---")
download_csv_button(forecast_display, "sales_forecast.csv", "Download forecast as CSV")

st.info(
    "This model uses a numeric time index plus month-of-year seasonality as features. "
    "It's intentionally simple and interpretable for portfolio purposes "
)

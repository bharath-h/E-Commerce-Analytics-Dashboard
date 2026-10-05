"""
utils/forecasting.py
---------------------
Simple monthly sales forecasting using scikit-learn.

Approach: aggregate Sales by calendar month, engineer a numeric time index
plus seasonal (month-of-year) features, then fit either Linear Regression
or Random Forest to predict the next N months.

This is intentionally kept simple and explainable for a portfolio project
rather than using a full time-series library (e.g. Prophet/ARIMA), but the
structure makes it easy to swap in a more advanced model later.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


def build_monthly_series(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate raw transactions into a monthly Sales series with time features."""
    monthly = (
        df.groupby(pd.Grouper(key="Order Date", freq="MS"))["Sales"]
        .sum()
        .reset_index()
        .rename(columns={"Order Date": "Date"})
    )
    monthly = monthly.sort_values("Date").reset_index(drop=True)
    monthly["Year-Month"] = monthly["Date"].dt.to_period("M").astype(str)
    monthly["time_index"] = np.arange(len(monthly))
    monthly["month_of_year"] = monthly["Date"].dt.month
    return monthly


def train_and_forecast(
    monthly: pd.DataFrame,
    model_type: str = "Random Forest",
    forecast_horizon: int = 6,
    test_size: float = 0.2,
) -> dict:
    """
    Train a regression model on the monthly sales series and produce a
    forward forecast plus holdout evaluation metrics.

    Parameters
    ----------
    monthly : pd.DataFrame
        Output of build_monthly_series().
    model_type : str
        "Linear Regression" or "Random Forest".
    forecast_horizon : int
        Number of future months to predict.
    test_size : float
        Fraction of historical months held out for evaluating MAE/RMSE/R².

    Returns
    -------
    dict with keys: model, history (with in-sample predictions),
    forecast (future months), metrics (MAE, RMSE, R2)
    """
    if len(monthly) < 6:
        raise ValueError(
            "Not enough monthly data points to train a forecasting model "
            "(need at least 6 months of history)."
        )

    features = ["time_index", "month_of_year"]
    X = monthly[features]
    y = monthly["Sales"]

    # Chronological split (no shuffling) since this is time-series data
    split_idx = max(1, int(len(monthly) * (1 - test_size)))
    X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
    y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]

    if model_type == "Linear Regression":
        model = LinearRegression()
    else:
        model = RandomForestRegressor(n_estimators=200, max_depth=6, random_state=42)

    model.fit(X_train, y_train)

    # Evaluate on holdout if we have any test rows, else fall back to train metrics
    if len(X_test) > 0:
        y_pred_eval = model.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred_eval)
        rmse = float(np.sqrt(mean_squared_error(y_test, y_pred_eval)))
        r2 = r2_score(y_test, y_pred_eval) if len(y_test) > 1 else float("nan")
    else:
        y_pred_eval = model.predict(X_train)
        mae = mean_absolute_error(y_train, y_pred_eval)
        rmse = float(np.sqrt(mean_squared_error(y_train, y_pred_eval)))
        r2 = r2_score(y_train, y_pred_eval) if len(y_train) > 1 else float("nan")

    # Refit on ALL historical data before projecting forward
    model.fit(X, y)
    monthly = monthly.copy()
    monthly["Predicted Sales"] = model.predict(X)

    last_date = monthly["Date"].max()
    last_index = monthly["time_index"].max()
    future_dates = pd.date_range(last_date + pd.offsets.MonthBegin(1), periods=forecast_horizon, freq="MS")
    future_df = pd.DataFrame({
        "Date": future_dates,
        "time_index": np.arange(last_index + 1, last_index + 1 + forecast_horizon),
        "month_of_year": future_dates.month,
    })
    future_df["Predicted Sales"] = model.predict(future_df[features])
    future_df["Year-Month"] = future_df["Date"].dt.to_period("M").astype(str)

    return {
        "model": model,
        "history": monthly,
        "forecast": future_df,
        "metrics": {"MAE": mae, "RMSE": rmse, "R2": r2},
    }

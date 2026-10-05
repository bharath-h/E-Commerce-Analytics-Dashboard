"""
utils/preprocessing.py
-----------------------
Data cleaning, validation, and feature engineering.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

REQUIRED_COLUMNS = [
    "Order Date", "Ship Date", "Sales", "Profit", "Quantity", "Discount",
    "Category", "Sub-Category", "Region", "State", "Segment",
    "Customer ID", "Customer Name", "Product ID", "Product Name",
]


def validate_columns(df: pd.DataFrame) -> list[str]:
    """Return a list of any required columns missing from the dataframe."""
    return [col for col in REQUIRED_COLUMNS if col not in df.columns]


@st.cache_data(show_spinner="Cleaning and preparing data...")
def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Full cleaning pipeline:
      - Drop exact duplicate rows
      - Parse date columns
      - Handle missing values sensibly per-column
      - Enforce numeric types on numeric columns
      - Engineer Month / Year / Quarter / Profit Margin columns

    Returns a new, cleaned dataframe (does not mutate the input).
    """
    data = df.copy()

    # --- Remove duplicates ---
    data = data.drop_duplicates()

    # --- Parse dates ---
    for date_col in ("Order Date", "Ship Date"):
        if date_col in data.columns:
            data[date_col] = pd.to_datetime(data[date_col], errors="coerce")

    # Drop rows where the order date couldn't be parsed at all (core to all analysis)
    if "Order Date" in data.columns:
        data = data.dropna(subset=["Order Date"])

    # --- Enforce numeric types ---
    for num_col in ("Sales", "Profit", "Quantity", "Discount"):
        if num_col in data.columns:
            data[num_col] = pd.to_numeric(data[num_col], errors="coerce")

    # --- Handle missing values ---
    # Numeric: fill with column median (robust to outliers common in sales data)
    for num_col in ("Sales", "Profit", "Quantity", "Discount"):
        if num_col in data.columns and data[num_col].isna().any():
            data[num_col] = data[num_col].fillna(data[num_col].median())

    # Categorical: fill with explicit "Unknown" label rather than dropping rows
    categorical_cols = ["Category", "Sub-Category", "Region", "State", "Segment",
                         "Ship Mode", "Customer Name", "Product Name", "City"]
    for cat_col in categorical_cols:
        if cat_col in data.columns:
            data[cat_col] = data[cat_col].fillna("Unknown")

    # Postal Code (if present) is not used analytically — fill with 0 to avoid dtype issues
    if "Postal Code" in data.columns:
        data["Postal Code"] = pd.to_numeric(data["Postal Code"], errors="coerce").fillna(0).astype(int)

    # --- Feature engineering ---
    if "Order Date" in data.columns:
        data["Year"] = data["Order Date"].dt.year
        data["Month"] = data["Order Date"].dt.month
        data["Month Name"] = data["Order Date"].dt.strftime("%b")
        data["Quarter"] = data["Order Date"].dt.quarter
        data["Year-Month"] = data["Order Date"].dt.to_period("M").astype(str)

    if {"Sales", "Profit"}.issubset(data.columns):
        with np.errstate(divide="ignore", invalid="ignore"):
            data["Profit Margin"] = np.where(
                data["Sales"] != 0, (data["Profit"] / data["Sales"]) * 100, 0
            )
        data["Profit Margin"] = data["Profit Margin"].round(2)

    if "Ship Date" in data.columns and "Order Date" in data.columns:
        data["Shipping Days"] = (data["Ship Date"] - data["Order Date"]).dt.days

    return data.reset_index(drop=True)


def get_missing_value_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return a tidy dataframe summarizing missing values per column."""
    missing = df.isna().sum()
    pct = (missing / len(df) * 100).round(2)
    summary = pd.DataFrame({
        "Column": missing.index,
        "Missing Count": missing.values,
        "Missing %": pct.values,
        "Dtype": df.dtypes.astype(str).values,
    })
    return summary[summary["Missing Count"] > 0].sort_values("Missing Count", ascending=False).reset_index(drop=True)


def apply_filters(
    df: pd.DataFrame,
    years: list | None = None,
    regions: list | None = None,
    states: list | None = None,
    categories: list | None = None,
    sub_categories: list | None = None,
    segments: list | None = None,
) -> pd.DataFrame:
    """Apply a set of sidebar filters, ignoring any that are None or empty (= "all")."""
    filtered = df.copy()

    def _filter(col: str, values):
        nonlocal filtered
        if values and col in filtered.columns:
            filtered = filtered[filtered[col].isin(values)]

    _filter("Year", years)
    _filter("Region", regions)
    _filter("State", states)
    _filter("Category", categories)
    _filter("Sub-Category", sub_categories)
    _filter("Segment", segments)

    return filtered

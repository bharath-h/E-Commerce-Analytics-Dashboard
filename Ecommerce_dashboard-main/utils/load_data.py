"""
utils/load_data.py
-------------------
Data loading utilities. Designed so the underlying CSV can be swapped out
(e.g. for the real Kaggle "Sample Superstore" dataset) without touching any
other part of the app, as long as column names follow the same schema:

Order ID, Order Date, Ship Date, Ship Mode, Customer ID, Customer Name,
Segment, Region, State, City, Category, Sub-Category, Product ID,
Product Name, Sales, Quantity, Discount, Profit
"""

from __future__ import annotations

import os

import pandas as pd
import streamlit as st

DEFAULT_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "SampleSuperstore.csv")

# Try a few common encodings since Kaggle's original file is often Latin-1 encoded.
CANDIDATE_ENCODINGS = ["utf-8", "latin1", "cp1252"]

# Some source CSVs (e.g. the Indian store-sales dataset) use slightly different
# column names for the same fields the rest of the app expects. Normalize them
# here so no other module needs to know about dataset-specific naming.
COLUMN_ALIASES = {
    "Category of Goods": "Category",
    "City Type": "City",
}


def _standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_map = {old: new for old, new in COLUMN_ALIASES.items() if old in df.columns and new not in df.columns}
    if rename_map:
        df = df.rename(columns=rename_map)
    return df


@st.cache_data(show_spinner="Loading dataset...")
def load_raw_data(file_path: str | None = None, uploaded_file=None) -> pd.DataFrame:
    """
    Load the raw e-commerce dataset from disk or an uploaded file object.

    Parameters
    ----------
    file_path : str, optional
        Path to a CSV file. Defaults to data/SampleSuperstore.csv.
    uploaded_file : UploadedFile, optional
        A Streamlit UploadedFile object (e.g. from st.file_uploader). If
        provided, takes precedence over file_path.

    Returns
    -------
    pd.DataFrame
        The raw, unprocessed dataset.

    Raises
    ------
    FileNotFoundError
        If no dataset can be located.
    ValueError
        If the file cannot be parsed with any known encoding.
    """
    if uploaded_file is not None:
        for encoding in CANDIDATE_ENCODINGS:
            try:
                uploaded_file.seek(0)
                return _standardize_columns(pd.read_csv(uploaded_file, encoding=encoding))
            except (UnicodeDecodeError, pd.errors.ParserError):
                continue
        raise ValueError("Could not parse the uploaded file with any supported encoding.")

    path = file_path or DEFAULT_DATA_PATH
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Dataset not found at '{path}'. Place your CSV at data/SampleSuperstore.csv "
            "or upload a file from the sidebar."
        )

    for encoding in CANDIDATE_ENCODINGS:
        try:
            return _standardize_columns(pd.read_csv(path, encoding=encoding))
        except (UnicodeDecodeError, pd.errors.ParserError):
            continue

    raise ValueError(f"Could not parse '{path}' with any supported encoding.")


def get_dataset(show_errors: bool = True) -> "pd.DataFrame | None":
    """
    Convenience wrapper used at the top of every page:
      - Loads the raw dataset (uploaded file from session_state, else default CSV)
      - Validates required columns
      - Runs the full cleaning/feature-engineering pipeline

    Returns None (after rendering an st.error) if the dataset can't be loaded,
    so pages should check for None and st.stop() if needed.
    """
    from utils.preprocessing import clean_data, validate_columns  # local import avoids circular import

    uploaded_file = st.session_state.get("uploaded_file")

    try:
        raw_df = load_raw_data(uploaded_file=uploaded_file)
    except (FileNotFoundError, ValueError) as exc:
        if show_errors:
            st.error(f"⚠️ {exc}")
        return None

    missing_cols = validate_columns(raw_df)
    if missing_cols:
        if show_errors:
            st.error(
                "⚠️ This dataset is missing required columns: "
                f"{', '.join(missing_cols)}. Please check the CSV schema."
            )
        return None

    return clean_data(raw_df)


def get_dataset_summary(df: pd.DataFrame) -> dict:
    """Return a small dict of high-level dataset statistics for display."""
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "memory_mb": round(df.memory_usage(deep=True).sum() / (1024 ** 2), 2),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_cells": int(df.isna().sum().sum()),
    }

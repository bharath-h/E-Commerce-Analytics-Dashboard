"""
utils/charts.py
----------------
Reusable Plotly chart builders, all styled for the dashboard's dark theme.
Every function returns a `plotly.graph_objects.Figure` ready to pass to
st.plotly_chart(fig, use_container_width=True).
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- Shared theme constants -------------------------------------------------

BG_COLOR = "rgba(0,0,0,0)"
PLOT_BG = "rgba(0,0,0,0)"
FONT_COLOR = "#E6E6E6"
GRID_COLOR = "rgba(255,255,255,0.08)"
ACCENT = "#6C5CE7"
COLOR_SEQUENCE = ["#6C5CE7", "#00CEC9", "#FDCB6E", "#FF7675", "#74B9FF", "#55EFC4", "#E17055", "#A29BFE"]


def _apply_dark_theme(fig: go.Figure, title: str | None = None, height: int = 380) -> go.Figure:
    fig.update_layout(
        title=title,
        paper_bgcolor=BG_COLOR,
        plot_bgcolor=PLOT_BG,
        font=dict(color=FONT_COLOR, size=13),
        margin=dict(l=20, r=20, t=50 if title else 20, b=20),
        height=height,
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor="#1E1E2E", font_color="#FFFFFF"),
    )
    fig.update_xaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR)
    fig.update_yaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR)
    return fig


def monthly_trend_chart(df: pd.DataFrame, value_col: str, title: str) -> go.Figure:
    """Line chart of a numeric column aggregated by Year-Month."""
    monthly = df.groupby("Year-Month", as_index=False)[value_col].sum().sort_values("Year-Month")
    fig = px.line(monthly, x="Year-Month", y=value_col, markers=True,
                  color_discrete_sequence=[ACCENT])
    fig.update_traces(line=dict(width=3), marker=dict(size=6))
    return _apply_dark_theme(fig, title)


def bar_by_category(df: pd.DataFrame, group_col: str, value_col: str, title: str,
                     top_n: int | None = None, ascending: bool = False) -> go.Figure:
    """Horizontal bar chart of value_col aggregated by group_col."""
    grouped = df.groupby(group_col, as_index=False)[value_col].sum()
    grouped = grouped.sort_values(value_col, ascending=ascending)
    if top_n:
        grouped = grouped.head(top_n)
    fig = px.bar(grouped, x=value_col, y=group_col, orientation="h",
                 color=value_col, color_continuous_scale="Purples")
    fig.update_layout(coloraxis_showscale=False)
    fig.update_yaxes(categoryorder="total ascending")
    return _apply_dark_theme(fig, title)


def region_sales_map_bar(df: pd.DataFrame, title: str = "Region-wise Sales") -> go.Figure:
    grouped = df.groupby("Region", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
    fig = px.bar(grouped, x="Region", y="Sales", color="Region",
                 color_discrete_sequence=COLOR_SEQUENCE)
    return _apply_dark_theme(fig, title)


def donut_chart(df: pd.DataFrame, group_col: str, value_col: str, title: str) -> go.Figure:
    grouped = df.groupby(group_col, as_index=False)[value_col].sum()
    fig = px.pie(grouped, names=group_col, values=value_col, hole=0.55,
                 color_discrete_sequence=COLOR_SEQUENCE)
    fig.update_traces(textinfo="percent+label", textfont_color=FONT_COLOR)
    return _apply_dark_theme(fig, title)


def correlation_heatmap(df: pd.DataFrame, numeric_cols: list[str],
                         title: str = "Correlation Heatmap") -> go.Figure:
    corr = df[numeric_cols].corr()
    fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="Purples", aspect="auto")
    fig.update_layout(coloraxis_showscale=True)
    return _apply_dark_theme(fig, title, height=420)


def scatter_chart(df: pd.DataFrame, x: str, y: str, color: str | None = None,
                   title: str = "") -> go.Figure:
    fig = px.scatter(df, x=x, y=y, color=color, opacity=0.7,
                      color_discrete_sequence=COLOR_SEQUENCE)
    return _apply_dark_theme(fig, title)


def shipping_mode_chart(df: pd.DataFrame, title: str = "Shipping Mode Analysis") -> go.Figure:
    grouped = df.groupby("Ship Mode", as_index=False).agg(
        Orders=("Order ID", "nunique"), Sales=("Sales", "sum")
    ).sort_values("Sales", ascending=False)
    fig = px.bar(grouped, x="Ship Mode", y="Sales", color="Ship Mode",
                 color_discrete_sequence=COLOR_SEQUENCE, text="Orders")
    fig.update_traces(texttemplate="%{text} orders", textposition="outside")
    return _apply_dark_theme(fig, title)


def forecast_chart(history: pd.DataFrame, forecast: pd.DataFrame,
                    date_col: str = "Year-Month", actual_col: str = "Sales",
                    pred_col: str = "Predicted Sales") -> go.Figure:
    """Combined actual-vs-predicted line chart for the forecasting page."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=history[date_col], y=history[actual_col], mode="lines+markers",
        name="Actual Sales", line=dict(color=ACCENT, width=3),
    ))
    fig.add_trace(go.Scatter(
        x=forecast[date_col], y=forecast[pred_col], mode="lines+markers",
        name="Predicted Sales", line=dict(color="#00CEC9", width=3, dash="dash"),
    ))
    return _apply_dark_theme(fig, "Actual vs Predicted Monthly Sales", height=430)

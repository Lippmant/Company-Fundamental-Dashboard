"""Plotting utilities for financial dashboard visualizations."""

import pandas as pd
import plotly.graph_objs as go
from plotly.subplots import make_subplots


# Common axis formatting for thousand separators
YAXIS_FORMAT = dict(tickformat=",.0f", separatethousands=True)
YAXIS_FORMAT_DECIMAL = dict(tickformat=",.2f", separatethousands=True)
XAXIS_FORMAT_EPS = dict(tickformat=",.2f", separatethousands=True)


def _create_base_layout(title: str, xaxis_title: str, yaxis_title: str, yaxis_format: dict = None) -> dict:
    """Create a base layout configuration for plots."""
    layout = {
        "title": title,
        "xaxis_title": xaxis_title,
        "yaxis_title": yaxis_title,
        "template": "plotly_white",
    }
    if yaxis_format:
        layout["yaxis"] = yaxis_format
    return layout


def line_plot(df: pd.DataFrame, x: str, y: str, title: str, yaxis_title: str) -> go.Figure:
    """Create a single line plot with markers.
    
    Args:
        df: DataFrame containing the data
        x: Column name for x-axis
        y: Column name for y-axis
        title: Plot title
        yaxis_title: Y-axis label
        
    Returns:
        Plotly Figure object
    """
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(x=df[x], y=df[y], mode="lines+markers", name=y)
    )
    fig.update_layout(
        **_create_base_layout(title, x, yaxis_title, YAXIS_FORMAT)
    )
    return fig


def multi_line_plot(df: pd.DataFrame, x: str, ys: list[str], title: str, yaxis_title: str) -> go.Figure:
    """Create a multi-line plot with markers.
    
    Args:
        df: DataFrame containing the data
        x: Column name for x-axis
        ys: List of column names for y-axis (multiple lines)
        title: Plot title
        yaxis_title: Y-axis label
        
    Returns:
        Plotly Figure object
    """
    fig = go.Figure()
    
    for y_col in ys:
        if y_col in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df[x], 
                    y=df[y_col], 
                    mode="lines+markers", 
                    name=y_col
                )
            )
    
    fig.update_layout(
        **_create_base_layout(title, x, yaxis_title, YAXIS_FORMAT)
    )
    return fig


def price_vs_eps_scatter(annual_price: pd.DataFrame, ratios_df: pd.DataFrame) -> go.Figure:
    """Create a scatter plot comparing stock price vs EPS.
    
    Args:
        annual_price: DataFrame with 'year' and 'close' columns
        ratios_df: DataFrame with 'date' and 'eps' columns
        
    Returns:
        Plotly Figure object
    """
    # Merge data on year
    tmp = ratios_df.copy()
    tmp["year"] = pd.to_datetime(tmp["date"]).dt.year
    merged = pd.merge(
        annual_price, 
        tmp[["year", "eps"]], 
        on="year", 
        how="inner"
    )

    fig = make_subplots(specs=[[{"secondary_y": False}]])
    fig.add_trace(
        go.Scatter(
            x=merged["eps"], 
            y=merged["close"], 
            mode="markers+text", 
            text=merged["year"].astype(str), 
            textposition="top center", 
            name="Price vs EPS"
        ),
        secondary_y=False,
    )
    
    fig.update_layout(
        title="Price vs EPS (annual)", 
        xaxis_title="EPS", 
        yaxis_title="Price", 
        template="plotly_white",
        xaxis=XAXIS_FORMAT_EPS,
        yaxis=YAXIS_FORMAT
    )
    return fig


def peer_compare_lines(
    df_left: pd.DataFrame, 
    df_right: pd.DataFrame, 
    x: str, 
    y: str, 
    left_name: str, 
    right_name: str, 
    title: str, 
    yaxis_title: str
) -> go.Figure:
    """Create a comparison plot with two lines (peer comparison).
    
    Args:
        df_left: DataFrame for first company
        df_right: DataFrame for second company
        x: Column name for x-axis
        y: Column name for y-axis
        left_name: Label for first company's line
        right_name: Label for second company's line
        title: Plot title
        yaxis_title: Y-axis label
        
    Returns:
        Plotly Figure object
    """
    fig = go.Figure()
    
    fig.add_trace(
        go.Scatter(
            x=df_left[x], 
            y=df_left[y], 
            mode="lines+markers", 
            name=left_name
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df_right[x], 
            y=df_right[y], 
            mode="lines+markers", 
            name=right_name
        )
    )
    
    fig.update_layout(
        **_create_base_layout(title, x, yaxis_title, YAXIS_FORMAT)
    )
    return fig


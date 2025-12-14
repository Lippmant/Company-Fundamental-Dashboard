import os

import pandas as pd
import streamlit as st

from yfinance_client import fetch_financial_statements, fetch_enterprise_value, fetch_historical_prices
from ratios import compute_ratios
from prices import compute_annual_price, compute_returns, compute_cagr
from plots import line_plot, multi_line_plot, price_vs_eps_scatter, peer_compare_lines


st.set_page_config(page_title="Company Fundamental Dashboard", layout="wide")


def format_number(value):
    """Format number with thousand separators."""
    if pd.isna(value):
        return None
    try:
        # For large numbers, use comma separators
        if abs(value) >= 1000:
            return f"{value:,.0f}"
        else:
            return f"{value:,.2f}"
    except (TypeError, ValueError):
        return value


def format_ratio(value):
    """Format ratio/percentage with appropriate decimals."""
    if pd.isna(value):
        return None
    try:
        # For ratios, show 2-4 decimal places
        if abs(value) >= 1:
            return f"{value:,.2f}"
        else:
            return f"{value:,.4f}"
    except (TypeError, ValueError):
        return value


@st.cache_data(show_spinner=False)
def load_company_data(ticker: str, years: int = 3) -> dict:
    fin = fetch_financial_statements(ticker, limit=years)
    ev = fetch_enterprise_value(ticker, limit=years)
    prices = fetch_historical_prices(ticker, years=years)
    ratios_df = compute_ratios(fin, ev)
    return {"fin": fin, "ev": ev, "prices": prices, "ratios": ratios_df}


def main() -> None:
    st.title("Company Fundamental Dashboard")
    st.write("Data source: Yahoo Finance (yfinance) - Free, no API key required")

    default_company = "TD"  # Toronto-Dominion Bank (TSX)
    peer_company = "RY"  # Royal Bank of Canada (TSX)
    years = 5

    c1, c2 = st.columns(2)
    with c1:
        ticker = st.text_input("Ticker", value=default_company)
    with c2:
        peer = st.text_input("Peer Ticker", value=peer_company)

    # No API key needed for yfinance

    # Load data with error handling
    try:
        with st.spinner(f"Loading data for {ticker}..."):
            data = load_company_data(ticker, years=years)
    except Exception as e:
        st.error(f"Error loading data for {ticker}: {str(e)}")
        st.info("💡 **Troubleshooting tips:**\n"
                "- Try a different ticker symbol (e.g., AAPL for Apple, MSFT for Microsoft)\n"
                "- Some stocks may not have complete financial data available\n"
                "- Make sure you have an internet connection")
        st.stop()

    try:
        with st.spinner(f"Loading data for {peer}..."):
            peer_data = load_company_data(peer)
    except Exception as e:
        st.warning(f"Error loading peer data for {peer}: {str(e)}")
        peer_data = None

    tabs = st.tabs(["Overview", "Ratios", "Price vs EPS", "Peer Comparison"]) 

    # Overview Tab
    with tabs[0]:
        st.subheader(f"{ticker} - Overview ({years} years)")
        
        # Check if income data exists
        if not data["fin"]["income"].empty and "revenue" in data["fin"]["income"].columns:
            inc = data["fin"]["income"].copy()
            # Remove duplicate columns if any exist
            inc = inc.loc[:, ~inc.columns.duplicated(keep='first')]
            # Select only the columns we need
            available_cols = ["date"]
            if "revenue" in inc.columns:
                available_cols.append("revenue")
            if "netIncome" in inc.columns:
                available_cols.append("netIncome")
            inc = inc[available_cols]
            inc["year"] = pd.to_datetime(inc["date"]).dt.year
            display_cols = [col for col in ["revenue", "netIncome"] if col in inc.columns]
            if display_cols:
                # Format numbers with thousand separators
                display_df = inc.set_index("year")[display_cols].copy()
                for col in display_cols:
                    if col in display_df.columns:
                        display_df[col] = display_df[col].apply(format_number)
                st.dataframe(display_df)
                # Only plot if we have columns to plot
                plot_cols = [col for col in ["revenue", "netIncome"] if col in inc.columns]
                if plot_cols:
                    st.plotly_chart(multi_line_plot(inc, x="date", ys=plot_cols, title="Revenue & Net Income", yaxis_title="USD"), use_container_width=True)
        else:
            st.warning("Income statement data not available.")

        # Price data
        prices_df = data["prices"]
        if not prices_df.empty:
            st.plotly_chart(line_plot(prices_df, x="date", y="close", title=f"Price History ({years}y)", yaxis_title="Price"), use_container_width=True)
            ann_price = compute_annual_price(prices_df)
            if not ann_price.empty:
                returns_df = compute_returns(ann_price)
                cagr = compute_cagr(ann_price["close"]) or 0.0
                st.metric("Price CAGR (approx)", f"{cagr*100:.2f}%")
                # Format returns dataframe
                display_returns = returns_df.copy()
                if "close" in display_returns.columns:
                    display_returns["close"] = display_returns["close"].apply(format_number)
                if "return" in display_returns.columns:
                    display_returns["return"] = display_returns["return"].apply(lambda x: f"{x*100:.2f}%" if pd.notna(x) else None)
                st.dataframe(display_returns)
        else:
            st.warning("Price data not available.")

    # Ratios Tab
    with tabs[1]:
        st.subheader(f"{ticker} - Ratios")
        r = data["ratios"].copy()
        if not r.empty:
            r["year"] = pd.to_datetime(r["date"]).dt.year
            # Format ratios dataframe
            display_ratios = r.set_index("year").drop(columns=["date"]).copy()
            # Format different columns appropriately
            for col in display_ratios.columns:
                if col in ["revenue", "netIncome", "totalAssets", "totalStockholdersEquity", "totalDebt"]:
                    # Large financial numbers - use thousand separators
                    display_ratios[col] = display_ratios[col].apply(format_number)
                elif col in ["eps"]:
                    # EPS - show 2 decimal places with separators
                    display_ratios[col] = display_ratios[col].apply(lambda x: f"{x:,.2f}" if pd.notna(x) else None)
                elif col in ["roe", "roa", "profit_margin"]:
                    # Convert ratios to percentages
                    display_ratios[col] = display_ratios[col].apply(lambda x: f"{x*100:.2f}%" if pd.notna(x) else None)
                elif col in ["de_ratio", "ev_ebitda"]:
                    # Ratios - format as decimals
                    display_ratios[col] = display_ratios[col].apply(format_ratio)
            st.dataframe(display_ratios)
            ratio_cols = [col for col in ["roe", "roa", "profit_margin"] if col in r.columns]
            if ratio_cols:
                st.plotly_chart(multi_line_plot(r, x="date", ys=ratio_cols, title="ROE, ROA, Profit Margin", yaxis_title="Ratio"), use_container_width=True)
            if "ev_ebitda" in r.columns:
                st.plotly_chart(line_plot(r, x="date", y="ev_ebitda", title="EV/EBITDA", yaxis_title="x"), use_container_width=True)
        else:
            st.warning("Ratio data not available.")

    # Price vs EPS Tab
    with tabs[2]:
        st.subheader(f"{ticker} - Price vs EPS")
        if not data["prices"].empty and not data["ratios"].empty:
            ann_price = compute_annual_price(data["prices"])  # year, close
            fig = price_vs_eps_scatter(ann_price, data["ratios"])
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("Price or ratio data not available for comparison.")

    # Peer Comparison Tab
    with tabs[3]:
        st.subheader(f"Peer Comparison: {ticker} vs {peer}")
        if peer_data is None:
            st.warning(f"Peer data for {peer} is not available.")
        else:
            r1 = data["ratios"].copy()
            r2 = peer_data["ratios"].copy()
            
            if not r1.empty and not r2.empty:
                r1["year"] = pd.to_datetime(r1["date"]).dt.year
                r2["year"] = pd.to_datetime(r2["date"]).dt.year
                
                if "roe" in r1.columns and "roe" in r2.columns:
                    st.plotly_chart(peer_compare_lines(r1, r2, x="date", y="roe", left_name=f"{ticker} ROE", right_name=f"{peer} ROE", title="ROE Comparison", yaxis_title="ROE"), use_container_width=True)
                if "profit_margin" in r1.columns and "profit_margin" in r2.columns:
                    st.plotly_chart(peer_compare_lines(r1, r2, x="date", y="profit_margin", left_name=f"{ticker} Profit Margin", right_name=f"{peer} Profit Margin", title="Profit Margin Comparison", yaxis_title="Margin"), use_container_width=True)

                # Price comparison (normalize to 100 at start)
                p1 = compute_annual_price(data["prices"]).copy()
                p2 = compute_annual_price(peer_data["prices"]).copy()
                if not p1.empty and not p2.empty:
                    p1["norm"] = 100 * p1["close"] / p1["close"].iloc[0]
                    p2["norm"] = 100 * p2["close"] / p2["close"].iloc[0]
                    fig = peer_compare_lines(p1, p2, x="year", y="norm", left_name=f"{ticker}", right_name=f"{peer}", title="Normalized Price (start=100)", yaxis_title="Index")
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("Ratio data not available for comparison.")


if __name__ == "__main__":
    main()


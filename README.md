# Company Fundamental Dashboard

This project builds a dashboard to visualize 3 years of fundamentals, ratios, and price relationships for TD Bank (with peer comparison to RBC). It uses Yahoo Finance (yfinance) as the data source - free, no API key required!

## Quickstart

1. Install dependencies
```bash
pip install -r requirements.txt
```

2. Run the Streamlit app
```bash
streamlit run app.py
```

The dashboard will open in your browser automatically.

## Configuration
- No API key required! Uses yfinance (Yahoo Finance) - completely free
- Default tickers: TD (Toronto-Dominion Bank), RY (Royal Bank of Canada)

## What’s included
- 3-year financial statements (income, balance sheet, cash flow)
- Ratios: ROE, ROA, Debt/Equity, Profit Margin, P/E, EV/EBITDA
- Multi-year trend charts (Plotly)
- Price vs EPS relationship and returns comparison
- Peer comparison (TD vs RY, but you can change to any tickers)

## Project Structure
- `app.py` - Main Streamlit application (entry point)
- `yfinance_client.py` - Data fetching from Yahoo Finance
- `ratios.py` - Financial ratio calculations (ROE, ROA, etc.)
- `prices.py` - Price and return calculations
- `plots.py` - Visualization functions using Plotly

## Notes
- Uses yfinance library which is free and doesn't require an API key
- Works with both US and international stocks (TD and RY are Canadian stocks on TSX)
- For Canadian stocks, yfinance typically uses the ticker without the .TO suffix (e.g., "TD" not "TD.TO")
- Data is cached by Streamlit to improve performance on subsequent loads


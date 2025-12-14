import pandas as pd


def compute_annual_price(df_prices: pd.DataFrame) -> pd.DataFrame:
    if df_prices.empty:
        return pd.DataFrame(columns=["year", "close"])
    tmp = df_prices.copy()
    tmp["year"] = tmp["date"].dt.year
    # Use last available close per year
    annual = tmp.sort_values(["year", "date"]).groupby("year").tail(1)
    return annual[["year", "close"]].reset_index(drop=True)


def compute_cagr(series: pd.Series, years: int | None = None) -> float | None:
    if series.empty or series.iloc[0] <= 0 or series.iloc[-1] <= 0:
        return None
    n = years if years is not None else (len(series) - 1)
    if n <= 0:
        return None
    return (series.iloc[-1] / series.iloc[0]) ** (1 / n) - 1


def compute_returns(annual_prices: pd.DataFrame) -> pd.DataFrame:
    if annual_prices.empty:
        return pd.DataFrame(columns=["year", "close", "return"])
    out = annual_prices.copy()
    out["return"] = out["close"].pct_change()
    return out


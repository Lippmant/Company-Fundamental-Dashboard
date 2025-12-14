from typing import Dict

import pandas as pd


def compute_ratios(fin: Dict[str, pd.DataFrame], ev_df: pd.DataFrame | None = None) -> pd.DataFrame:
    income = fin["income"].copy()
    balance = fin["balance"].copy()

    # Handle empty dataframes
    if income.empty or balance.empty:
        return pd.DataFrame()
    
    if "date" not in income.columns or "date" not in balance.columns:
        return pd.DataFrame()

    # Ensure consistent date-type and merge on date
    income["date"] = pd.to_datetime(income["date"])  # reported date
    balance["date"] = pd.to_datetime(balance["date"])  # reported date

    df = pd.merge(income, balance, on="date", suffixes=("_inc", "_bal"), how="outer")
    
    if df.empty:
        return pd.DataFrame()

    # Helper function to get column, handling suffixes
    def get_col(df: pd.DataFrame, col_name: str, prefer_suffix: str = "_inc") -> pd.Series:
        # Try exact match first
        if col_name in df.columns:
            result = df[col_name]
        # Try with income suffix
        elif f"{col_name}_inc" in df.columns:
            result = df[f"{col_name}_inc"]
        # Try with balance suffix
        elif f"{col_name}_bal" in df.columns:
            result = df[f"{col_name}_bal"]
        else:
            # Return empty series with same index
            return pd.Series(dtype=float, index=df.index)
        
        # Ensure it's a Series, not DataFrame
        if isinstance(result, pd.DataFrame):
            result = result.iloc[:, 0] if result.shape[1] > 0 else pd.Series(dtype=float, index=df.index)
        return result

    # Get fields, handling merged columns with suffixes
    net_income = get_col(df, "netIncome", "_inc")
    revenue = get_col(df, "revenue", "_inc")
    total_assets = get_col(df, "totalAssets", "_bal")
    total_equity = get_col(df, "totalStockholdersEquity", "_bal")
    total_debt = get_col(df, "totalDebt", "_bal")
    shares = get_col(df, "weightedAverageShsOut", "_inc")
    if shares.isna().all() or (shares == 0).all():
        shares = get_col(df, "weightedAverageShsOutDil", "_inc")

    # Calculate ratios, ensuring we get Series not DataFrame
    eps_calc = net_income / shares
    if isinstance(eps_calc, pd.DataFrame):
        eps_calc = eps_calc.iloc[:, 0] if eps_calc.shape[1] > 0 else pd.Series(dtype=float, index=df.index)
    df["eps"] = eps_calc.replace([pd.NA, pd.NaT, float('inf'), -float('inf')], pd.NA)
    
    profit_margin_calc = net_income / revenue
    if isinstance(profit_margin_calc, pd.DataFrame):
        profit_margin_calc = profit_margin_calc.iloc[:, 0] if profit_margin_calc.shape[1] > 0 else pd.Series(dtype=float, index=df.index)
    df["profit_margin"] = profit_margin_calc.replace([pd.NA, pd.NaT, float('inf'), -float('inf')], pd.NA)
    
    roe_calc = net_income / total_equity
    if isinstance(roe_calc, pd.DataFrame):
        roe_calc = roe_calc.iloc[:, 0] if roe_calc.shape[1] > 0 else pd.Series(dtype=float, index=df.index)
    df["roe"] = roe_calc.replace([pd.NA, pd.NaT, float('inf'), -float('inf')], pd.NA)
    
    roa_calc = net_income / total_assets
    if isinstance(roa_calc, pd.DataFrame):
        roa_calc = roa_calc.iloc[:, 0] if roa_calc.shape[1] > 0 else pd.Series(dtype=float, index=df.index)
    df["roa"] = roa_calc.replace([pd.NA, pd.NaT, float('inf'), -float('inf')], pd.NA)
    
    de_ratio_calc = total_debt / total_equity
    if isinstance(de_ratio_calc, pd.DataFrame):
        de_ratio_calc = de_ratio_calc.iloc[:, 0] if de_ratio_calc.shape[1] > 0 else pd.Series(dtype=float, index=df.index)
    df["de_ratio"] = de_ratio_calc.replace([pd.NA, pd.NaT, float('inf'), -float('inf')], pd.NA)

    # P/E and EV/EBITDA need price and EV/EBITDA data. Price will be matched in app by year-end.
    if ev_df is not None and not ev_df.empty:
        ev_df = ev_df.copy()
        ev_df["date"] = pd.to_datetime(ev_df["date"])  # statement date
        # EV/EBITDA uses ebitda from income
        merged = pd.merge(df, ev_df[["date", "enterpriseValue"]], on="date", how="left")
        ebitda = merged.get("ebitda", pd.Series(dtype=float))
        merged["ev_ebitda"] = (merged["enterpriseValue"] / ebitda).replace([pd.NA, pd.NaT], pd.NA)
        df = merged

    # Build output columns, using the helper to get the right column names
    out_data = {"date": df["date"]}
    
    # Get the actual column values (handling suffixes)
    revenue_col = get_col(df, "revenue", "_inc")
    net_income_col = get_col(df, "netIncome", "_inc")
    total_assets_col = get_col(df, "totalAssets", "_bal")
    total_equity_col = get_col(df, "totalStockholdersEquity", "_bal")
    total_debt_col = get_col(df, "totalDebt", "_bal")
    
    out_data["revenue"] = revenue_col
    out_data["netIncome"] = net_income_col
    out_data["totalAssets"] = total_assets_col
    out_data["totalStockholdersEquity"] = total_equity_col
    out_data["totalDebt"] = total_debt_col
    out_data["eps"] = df["eps"]
    out_data["profit_margin"] = df["profit_margin"]
    out_data["roe"] = df["roe"]
    out_data["roa"] = df["roa"]
    out_data["de_ratio"] = df["de_ratio"]
    
    if "ev_ebitda" in df.columns:
        out_data["ev_ebitda"] = df["ev_ebitda"]
    
    result_df = pd.DataFrame(out_data)
    return result_df.sort_values("date").reset_index(drop=True)


import pandas as pd
import yfinance as yf
from typing import Dict


def fetch_financial_statements(ticker: str, limit: int = 3) -> Dict[str, pd.DataFrame]:
    """Fetch financial statements using yfinance.
    
    Returns dict with keys: income, balance, cashflow. Each value is a DataFrame sorted by date ascending.
    """
    try:
        stock = yf.Ticker(ticker)
        
        # Get financial statements
        income = stock.financials.T  # Transpose to get years as rows
        balance = stock.balance_sheet.T
        cashflow = stock.cashflow.T
        
        # Convert to standard format with date column
        def format_df(df: pd.DataFrame, statement_type: str = "income") -> pd.DataFrame:
            if df.empty:
                return pd.DataFrame()
            df = df.copy()
            df.reset_index(inplace=True)
            df.rename(columns={'index': 'date'}, inplace=True)
            df['date'] = pd.to_datetime(df['date'])
            
            # Map yfinance column names to standardized column names (case-insensitive search)
            # Use a set to track which target names we've already mapped to avoid duplicates
            mapped_targets = set()
            col_map = {}
            
            for col in df.columns:
                if col == 'date':  # Skip date column
                    continue
                    
                col_lower = str(col).lower()
                target_name = None
                
                # Revenue mapping - prefer "Total Revenue" over just "Revenue"
                if 'total revenue' in col_lower and 'revenue' not in mapped_targets:
                    target_name = 'revenue'
                elif 'revenue' in col_lower and 'revenue' not in mapped_targets and 'total' not in col_lower:
                    target_name = 'revenue'
                # Net Income mapping
                elif 'net income' in col_lower and 'netIncome' not in mapped_targets:
                    target_name = 'netIncome'
                # Assets mapping
                elif 'total assets' in col_lower and 'totalAssets' not in mapped_targets:
                    target_name = 'totalAssets'
                # Equity mapping - prefer more specific names
                elif ('total stockholders equity' in col_lower or 'total stockholders\' equity' in col_lower) and 'totalStockholdersEquity' not in mapped_targets:
                    target_name = 'totalStockholdersEquity'
                elif 'stockholders equity' in col_lower and 'totalStockholdersEquity' not in mapped_targets and 'total' not in col_lower:
                    target_name = 'totalStockholdersEquity'
                # Debt mapping
                elif 'total debt' in col_lower and 'totalDebt' not in mapped_targets:
                    target_name = 'totalDebt'
                # Shares mapping - prefer weighted average
                elif 'weighted average shares' in col_lower and 'weightedAverageShsOut' not in mapped_targets:
                    target_name = 'weightedAverageShsOut'
                elif ('shares outstanding' in col_lower or 'shares' in col_lower) and 'weightedAverageShsOut' not in mapped_targets:
                    target_name = 'weightedAverageShsOut'
                # EBITDA mapping
                elif 'ebitda' in col_lower and 'ebitda' not in mapped_targets:
                    target_name = 'ebitda'
                
                # Only map if we haven't already mapped to this target
                if target_name and target_name not in mapped_targets:
                    col_map[col] = target_name
                    mapped_targets.add(target_name)
            
            # Rename columns (only the ones in col_map)
            df.rename(columns=col_map, inplace=True)
            
            # Drop any remaining duplicate columns (keep first occurrence)
            df = df.loc[:, ~df.columns.duplicated(keep='first')]
            
            # Limit to requested number of years
            df = df.sort_values('date', ascending=False).head(limit)
            df = df.sort_values('date').reset_index(drop=True)
            
            # Final check: remove any duplicate columns that might still exist
            df = df.loc[:, ~df.columns.duplicated(keep='first')]
            
            return df
        
        return {
            "income": format_df(income, "income"),
            "balance": format_df(balance, "balance"),
            "cashflow": format_df(cashflow, "cashflow"),
        }
    except Exception as e:
        # Return empty dataframes on error
        return {
            "income": pd.DataFrame(),
            "balance": pd.DataFrame(),
            "cashflow": pd.DataFrame(),
        }


def fetch_enterprise_value(ticker: str, limit: int = 3) -> pd.DataFrame:
    """Fetch enterprise value data (yfinance doesn't have this directly, return empty)."""
    return pd.DataFrame()


def fetch_historical_prices(ticker: str, years: int = 3) -> pd.DataFrame:
    """Fetch historical price data."""
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=f"{years}y")
        if hist.empty:
            return pd.DataFrame()
        df = pd.DataFrame({
            'date': hist.index,
            'close': hist['Close'].values
        })
        df = df.reset_index(drop=True)
        return df
    except Exception:
        return pd.DataFrame()


def fetch_quote(ticker: str) -> pd.DataFrame:
    """Fetch current quote."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        return pd.DataFrame([info])
    except Exception:
        return pd.DataFrame()


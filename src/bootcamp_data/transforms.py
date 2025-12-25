"""Data transformation functions."""
import pandas as pd
import numpy as np


def parse_dates(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Parse datetime column with error handling.
    
    Args:
        df: DataFrame containing the date column
        col: Column name to parse
        
    Returns:
        DataFrame with parsed datetime column
    """
    df = df.copy()
    df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def winsorize_outliers(df: pd.DataFrame, col: str, limits=(0.01, 0.99)) -> pd.DataFrame:
    """Winsorize outliers at specified quantiles.
    
    Args:
        df: DataFrame containing the column
        col: Column name to winsorize
        limits: Tuple of (lower_quantile, upper_quantile)
        
    Returns:
        DataFrame with winsorized column added
    """
    df = df.copy()
    lower, upper = df[col].quantile(limits)
    df[f"{col}_winsorized"] = df[col].clip(lower, upper)
    return df


def calculate_revenue_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate revenue-related metrics.
    
    Args:
        df: DataFrame with amount and status columns
        
    Returns:
        DataFrame with added revenue metrics
    """
    df = df.copy()
    
    if "amount" in df.columns:
        df["revenue"] = df["amount"]
        df["is_refund"] = df.get("status_clean", "") == "refund"
        df["revenue_net"] = df["revenue"] * (~df["is_refund"])
    
    return df


def detect_anomalies(df: pd.DataFrame, col: str, method="iqr", threshold=1.5) -> pd.Series:
    """Detect anomalies using IQR method.
    
    Args:
        df: DataFrame containing the column
        col: Column name to check
        method: Detection method (currently only 'iqr')
        threshold: IQR multiplier for outlier detection
        
    Returns:
        Boolean Series indicating anomalies
    """
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1
    
    lower = q1 - threshold * iqr
    upper = q3 + threshold * iqr
    
    return ~df[col].between(lower, upper)

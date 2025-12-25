"""Data quality and cleaning functions."""
import pandas as pd
from typing import List, Dict, Optional


def require_columns(df: pd.DataFrame, cols: List[str]):
    """Check that required columns exist.
    
    Args:
        df: DataFrame to check
        cols: List of required column names
        
    Raises:
        ValueError: If any required columns are missing
    """
    missing = set(cols) - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def assert_non_empty(df: pd.DataFrame, name: str):
    """Fail if DataFrame is empty.
    
    Args:
        df: DataFrame to check
        name: Name for error message
        
    Raises:
        ValueError: If DataFrame is empty
    """
    if len(df) == 0:
        raise ValueError(f"{name} is empty")


def assert_unique_key(df: pd.DataFrame, key: str, allow_na: bool = False):
    """Ensure key column has unique values.
    
    Args:
        df: DataFrame to check
        key: Column name to check for uniqueness
        allow_na: Whether to allow null values
        
    Raises:
        ValueError: If key has nulls (when not allowed) or duplicates
    """
    if not allow_na and df[key].isna().any():
        raise ValueError(f"{key} contains null values")
    
    if df[key].duplicated().any():
        raise ValueError(f"{key} contains duplicate values")


def assert_in_range(s: pd.Series, lo: float, hi: float, name: str):
    """Validate that values are in expected range.
    
    Args:
        s: Series to check
        lo: Lower bound (inclusive)
        hi: Upper bound (inclusive)
        name: Name for error message
        
    Raises:
        ValueError: If values are outside range
    """
    valid = s.between(lo, hi) | s.isna()
    if not valid.all():
        bad_count = (~valid).sum()
        raise ValueError(f"{name} has {bad_count} values outside [{lo}, {hi}]")


def enforce_schema(df: pd.DataFrame) -> pd.DataFrame:
    """Fix dtypes and handle basic cleaning.
    
    Args:
        df: DataFrame to clean
        
    Returns:
        DataFrame with enforced schema
    """
    df = df.copy()
    
    # Convert ID columns to strings
    for col in df.select_dtypes(include="object").columns:
        if col.endswith("_id"):
            df[col] = df[col].astype(str)
    
    return df


def normalize_text(s: pd.Series) -> pd.Series:
    """Clean text: lowercase, strip whitespace.
    
    Args:
        s: Series of text values
        
    Returns:
        Series with normalized text
    """
    return s.str.lower().str.strip()


def apply_mapping(s: pd.Series, mapping: Dict) -> pd.Series:
    """Map values using provided dictionary.
    
    Args:
        s: Series to map
        mapping: Dictionary of old -> new values
        
    Returns:
        Series with mapped values
    """
    return s.map(mapping).fillna(s)


def add_missing_flags(df: pd.DataFrame, cols: List[str]) -> pd.DataFrame:
    """Add boolean columns tracking missingness.
    
    Args:
        df: DataFrame to augment
        cols: Columns to track missingness for
        
    Returns:
        DataFrame with added _missing columns
    """
    df = df.copy()
    for col in cols:
        if col in df.columns:
            df[f"{col}_missing"] = df[col].isna()
    return df

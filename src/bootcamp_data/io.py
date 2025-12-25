import pandas as pd
from pathlib import Path

def read_orders_csv(path: Path) -> pd.DataFrame:
    """
    Read orders CSV and ensure numeric columns are properly typed.
    Invalid numeric values are converted to NaN.
    """
    df = pd.read_csv(path)

    # Convert numeric columns, invalid values become NaN
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")

    return df

def read_users_csv(path: Path) -> pd.DataFrame:
    """
    Read users CSV and ensure numeric columns are properly typed.
    """
    df = pd.read_csv(path)

    # Convert numeric columns if any, e.g., age
    if "age" in df.columns:
        df["age"] = pd.to_numeric(df["age"], errors="coerce")

    return df

def write_parquet(df: pd.DataFrame, path: Path):
    """
    Write DataFrame to parquet.
    """
    df.to_parquet(path, index=False)



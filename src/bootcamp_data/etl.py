"""ETL pipeline for Week 2 bootcamp project.

This file contains the Paths dataclass and will be expanded with
ETL functions in subsequent steps.
"""
from dataclasses import dataclass
from pathlib import Path
import pandas as pd


@dataclass(frozen=True)
class Paths:
    """Data class to hold all project paths."""
    root: Path
    raw: Path
    cache: Path
    processed: Path
    external: Path
    
    @classmethod
    def from_root(cls, root: Path):
        """Create Paths from root directory.
        
        Args:
            root: Root directory of the project
            
        Returns:
            Paths object with all subdirectories configured
            
        Example:
            >>> cfg = Paths.from_root(Path("/home/user/bootcamp"))
            >>> print(cfg.raw)
            /home/user/bootcamp/data/raw
        """
        root = Path(root)
        return cls(
            root=root,
            raw=root / "data" / "raw",
            cache=root / "data" / "cache",
            processed=root / "data" / "processed",
            external=root / "data" / "external"
        )


# Example usage
if __name__ == "__main__":
    # Create paths configuration
    cfg = Paths.from_root(Path.cwd())
    
    print("Project Paths Configuration:")
    print(f"  Root:      {cfg.root}")
    print(f"  Raw:       {cfg.raw}")
    print(f"  Cache:     {cfg.cache}")
    print(f"  Processed: {cfg.processed}")
    print(f"  External:  {cfg.external}")


def load_inputs(cfg: Paths):
    """Load raw data files.
    
    Args:
        cfg: Paths configuration object
        
    Returns:
        tuple: (orders_df, users_df)
    """
    from .io import read_orders_csv, read_users_csv
    
    print("Loading input data...")
    
    orders = read_orders_csv(cfg.raw / "orders.csv")
    users = read_users_csv(cfg.raw / "users.csv")
    
    print(f"  ✓ Orders: {len(orders):,} rows")
    print(f"  ✓ Users: {len(users):,} rows")
    
    return orders, users


def transform(orders: pd.DataFrame, users: pd.DataFrame):
    """Apply all transformations and quality checks.
    
    Args:
        orders: Raw orders DataFrame
        users: Raw users DataFrame
        
    Returns:
        tuple: (orders_clean, users_clean, analytics_table)
    """
    from .quality import (
        require_columns, assert_non_empty, assert_unique_key,
        enforce_schema, normalize_text, add_missing_flags
    )
    from .transforms import (
        parse_dates, winsorize_outliers, calculate_revenue_metrics
    )
    
    print("\nApplying transformations...")
    
    # Day 2: Quality & Cleaning
    print("  Step 1/5: Validating schema...")
    require_columns(orders, ["order_id", "user_id", "amount", "status", "created_at"])
    require_columns(users, ["user_id", "country"])
    
    assert_non_empty(orders, "orders")
    assert_non_empty(users, "users")
    
    assert_unique_key(orders, "order_id", allow_na=False)
    assert_unique_key(users, "user_id", allow_na=False)
    
    print("  Step 2/5: Cleaning data...")
    orders = enforce_schema(orders)
    users = enforce_schema(users)
    
    # Normalize text fields
    if "status" in orders.columns:
        orders["status_clean"] = normalize_text(orders["status"])
    
    if "country" in users.columns:
        users["country_clean"] = normalize_text(users["country"])
    
    # Track missing values
    orders = add_missing_flags(orders, ["amount", "created_at"])
    
    print("  Step 3/5: Parsing dates...")
    # Day 3: Datetime handling
    orders = parse_dates(orders, "created_at")
    
    print("  Step 4/5: Handling outliers...")
    # Winsorize amounts at 1st and 99th percentiles
    if "amount" in orders.columns:
        orders = winsorize_outliers(orders, "amount", limits=(0.01, 0.99))
    
    print("  Step 5/5: Joining tables...")
    # Join orders with users
    analytics = orders.merge(
        users[["user_id", "country_clean"]],
        on="user_id",
        how="left",
        indicator=True
    )
    
    # Calculate metrics
    analytics = calculate_revenue_metrics(analytics)
    
    print("  ✓ Transform complete!")
    
    return orders, users, analytics


def calculate_metadata(orders_raw, users_raw, analytics):
    """Calculate run metadata and quality stats.
    
    Args:
        orders_raw: Original orders DataFrame
        users_raw: Original users DataFrame
        analytics: Final analytics table
        
    Returns:
        dict: Metadata with row counts and quality metrics
    """
    from datetime import datetime
    
    metadata = {
        "run_timestamp": datetime.now().isoformat(),
        "rows_in_orders_raw": len(orders_raw),
        "rows_in_users": len(users_raw),
        "rows_out_analytics": len(analytics),
        "missing_created_at": int(orders_raw["created_at"].isna().sum()),
        "missing_amount": int(orders_raw["amount"].isna().sum()),
        "country_match_rate": float((analytics["_merge"] == "both").mean()),
        "unique_users": int(analytics["user_id"].nunique()),
        "date_range": {
            "min": str(analytics["created_at"].min()) if "created_at" in analytics else None,
            "max": str(analytics["created_at"].max()) if "created_at" in analytics else None,
        },
        "config": {
            "outlier_method": "winsorize",
            "outlier_limits": [0.01, 0.99],
        }
    }
    return metadata


def load_outputs(cfg: Paths, orders, users, analytics, metadata):
    """Write processed data and metadata.
    
    Args:
        cfg: Paths configuration
        orders: Cleaned orders DataFrame
        users: Cleaned users DataFrame
        analytics: Analytics table
        metadata: Run metadata dictionary
    """
    import json
    from .io import write_parquet
    
    print("\nWriting outputs...")
    
    cfg.processed.mkdir(parents=True, exist_ok=True)
    
    write_parquet(orders, cfg.processed / "orders_clean.parquet")
    write_parquet(users, cfg.processed / "users.parquet")
    write_parquet(analytics, cfg.processed / "analytics_table.parquet")
    
    meta_path = cfg.processed / "_run_meta.json"
    with open(meta_path, "w") as f:
        json.dump(metadata, f, indent=2)
    
    print(f"  ✓ orders_clean.parquet ({len(orders):,} rows)")
    print(f"  ✓ users.parquet ({len(users):,} rows)")
    print(f"  ✓ analytics_table.parquet ({len(analytics):,} rows)")
    print(f"  ✓ _run_meta.json")


def run_etl(cfg: Paths):
    """Run the complete ETL pipeline.
    
    Args:
        cfg: Paths configuration
        
    Returns:
        dict: Run metadata
    """
    print("="*60)
    print("WEEK 2 ETL PIPELINE")
    print("="*60)
    
    # Load
    orders_raw, users_raw = load_inputs(cfg)
    
    # Transform
    orders_clean, users_clean, analytics = transform(orders_raw, users_raw)
    
    # Metadata
    metadata = calculate_metadata(orders_raw, users_raw, analytics)
    
    # Load outputs
    load_outputs(cfg, orders_clean, users_clean, analytics, metadata)
    
    print("\n" + "="*60)
    print("ETL COMPLETE ✓")
    print("="*60)
    
    return metadata

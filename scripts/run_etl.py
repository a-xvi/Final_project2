"""ETL entrypoint script."""
from pathlib import Path
import sys

# Add src to path
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))

from bootcamp_data.etl import Paths, run_etl


def main():
    """Run the ETL pipeline."""
    # Define paths
    cfg = Paths.from_root(ROOT)
    
    # Ensure directories exist
    cfg.raw.mkdir(parents=True, exist_ok=True)
    cfg.processed.mkdir(parents=True, exist_ok=True)
    
    # Run ETL
    metadata = run_etl(cfg)
    
    print(f"\nRun metadata saved to {cfg.processed / '_run_meta.json'}")
    print(f"\nNext steps:")
    print(f"  1. Open notebooks/eda.ipynb")
    print(f"  2. Review reports/summary.md")
    print(f"  3. Check data/processed/ for outputs")


if __name__ == "__main__":
    main()

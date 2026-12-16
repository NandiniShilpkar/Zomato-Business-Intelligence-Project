"""Raw CSV discovery and loading."""
from pathlib import Path
import pandas as pd
from src.config import RAW_DATA_DIR

def list_csv_files(data_dir: Path = RAW_DATA_DIR) -> list[Path]:
    """List CSV files in the raw data directory."""
    if not data_dir.exists():
        raise FileNotFoundError(f"Missing raw data directory: {data_dir}")
    return sorted(data_dir.glob("*.csv"))

def load_csv(path: Path) -> pd.DataFrame:
    """Load a CSV for profiling without modifying source data."""
    try:
        return pd.read_csv(path, low_memory=False)
    except (OSError, pd.errors.ParserError, UnicodeDecodeError) as exc:
        raise RuntimeError(f"Unable to read {path.name}: {exc}") from exc

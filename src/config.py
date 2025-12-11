from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATA_CSV = DATA_DIR / "Operations_analyst_data.csv"
DUCKDB_PATH = PROJECT_ROOT / "cloudwalk.duckdb"

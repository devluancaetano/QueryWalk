import duckdb
import pandas as pd
from .config import DUCKDB_PATH

def run_query(sql: str) -> pd.DataFrame:
    """Executa uma query SQL no arquivo DuckDB e retorna um DataFrame."""
    con = duckdb.connect(str(DUCKDB_PATH))
    try:
        df = con.execute(sql).fetchdf()
        return df
    finally:
        con.close()

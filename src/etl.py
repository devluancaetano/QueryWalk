import pandas as pd
import duckdb
from .config import DATA_CSV, DUCKDB_PATH

DDL = """
CREATE TABLE transactions (
  day TEXT,
  entity TEXT,
  product TEXT,
  price_tier TEXT,
  anticipation_method TEXT,
  payment_method TEXT,
  installments INTEGER,
  amount_transacted DOUBLE,
  quantity_transactions INTEGER,
  quantity_of_merchants INTEGER
);
"""

def read_csv_safely(path=DATA_CSV) -> pd.DataFrame:
    df = pd.read_csv(path, sep=",", encoding="utf-8", skip_blank_lines=True)
    df.columns = [c.strip().lower() for c in df.columns]
    return df

def load_csv_to_duckdb():
    print(f"Lendo CSV em: {DATA_CSV}")
    df = read_csv_safely(DATA_CSV)

    con = duckdb.connect(str(DUCKDB_PATH))

    con.execute("DROP TABLE IF EXISTS transactions;")
    con.execute(DDL)

    con.register("df_in", df)

    #lista explícita de colunas
    con.execute("""
        INSERT INTO transactions (
            day, entity, product, price_tier, anticipation_method,
            payment_method, installments, amount_transacted,
            quantity_transactions, quantity_of_merchants
        )
        SELECT
            CAST(day AS TEXT),
            CAST(entity AS TEXT),
            CAST(product AS TEXT),
            CAST(price_tier AS TEXT),
            CAST(anticipation_method AS TEXT),
            CAST(payment_method AS TEXT),
            CAST(installments AS INTEGER),
            CAST(amount_transacted AS DOUBLE),
            CAST(quantity_transactions AS INTEGER),
            CAST(quantity_of_merchants AS INTEGER)
        FROM df_in;
    """)
    con.close()
    print(f"DuckDB atualizado: {DUCKDB_PATH}")

if __name__ == "__main__":
    load_csv_to_duckdb()

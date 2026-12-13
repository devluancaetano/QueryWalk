import duckdb
import pytest

from src import sql_executor


@pytest.fixture
def tiny_db(tmp_path, monkeypatch):
    db = tmp_path / "test.duckdb"
    con = duckdb.connect(str(db))
    con.execute("CREATE TABLE transactions (product TEXT, amount_transacted DOUBLE)")
    con.execute("INSERT INTO transactions VALUES ('pos', 10), ('pos', 5), ('link', 3)")
    con.close()
    monkeypatch.setattr(sql_executor, "DUCKDB_PATH", db)
    return db


def test_run_query_returns_dataframe(tiny_db):
    df = sql_executor.run_query(
        "SELECT product, SUM(amount_transacted) AS tpv FROM transactions "
        "GROUP BY product ORDER BY tpv DESC"
    )
    assert df["product"].tolist() == ["pos", "link"]
    assert df["tpv"].tolist() == [15.0, 3.0]


def test_generated_sql_cannot_modify_data(tiny_db):
    with pytest.raises(duckdb.Error):
        sql_executor.run_query("DROP TABLE transactions")
    assert len(sql_executor.run_query("SELECT * FROM transactions")) == 3

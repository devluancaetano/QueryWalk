from src.nl_to_sql import clean_sql


def test_plain_sql_gets_single_semicolon():
    assert clean_sql("SELECT 1") == "SELECT 1;"
    assert clean_sql("SELECT 1;;  ") == "SELECT 1;"


def test_markdown_fence_is_removed():
    answer = "Here you go:\n```sql\nSELECT product FROM transactions;\n```"
    assert clean_sql(answer) == "SELECT product FROM transactions;"


def test_fence_without_language_is_removed():
    assert clean_sql("```\nSELECT 2\n```") == "SELECT 2;"

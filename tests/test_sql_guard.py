import pytest
from querypilot.sql_guard import validate_sql

def test_select_gets_default_limit():
    assert validate_sql("SELECT * FROM orders").endswith("LIMIT 100")

def test_existing_limit_is_preserved():
    assert validate_sql("SELECT * FROM orders LIMIT 5").endswith("LIMIT 5")

@pytest.mark.parametrize("sql",["DELETE FROM orders","DROP TABLE orders","UPDATE orders SET status='x'","PRAGMA table_info(orders)","SELECT 1; SELECT 2","ATTACH DATABASE 'x' AS y"])
def test_rejects_unsafe_or_multiple_statements(sql):
    with pytest.raises(ValueError): validate_sql(sql)

def test_with_query_is_allowed():
    assert validate_sql("WITH totals AS (SELECT 1 AS n) SELECT n FROM totals").startswith("WITH")

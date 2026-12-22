from scripts.seed_database import seed
from querypilot.database import execute_select

def test_seeded_database_has_expected_tables(tmp_path):
    db=tmp_path/"sales.db"; seed(db)
    result=execute_select("SELECT COUNT(*) AS total FROM orders",db)
    assert result["rows"][0]["total"] == 4

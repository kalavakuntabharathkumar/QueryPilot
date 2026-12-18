"""Read-only SQLite access and schema helpers."""
import sqlite3
from pathlib import Path
from .config import DATABASE_PATH, QUERY_TIMEOUT_SECONDS

def connect_readonly(path: Path = DATABASE_PATH):
    resolved=Path(path).resolve()
    if not resolved.exists(): raise FileNotFoundError(f"Database not found: {resolved}. Run scripts/seed_database.py first.")
    conn=sqlite3.connect(f"file:{resolved.as_posix()}?mode=ro",uri=True,timeout=QUERY_TIMEOUT_SECONDS)
    conn.row_factory=sqlite3.Row
    conn.execute("PRAGMA query_only = ON")
    return conn

def get_schema(path: Path = DATABASE_PATH):
    with connect_readonly(path) as conn:
        rows=conn.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()
    return "\n".join(row["sql"] for row in rows if row["sql"])

def execute_select(sql: str, path: Path = DATABASE_PATH, limit: int = 100):
    with connect_readonly(path) as conn:
        cursor=conn.execute(sql)
        columns=[item[0] for item in cursor.description or []]
        rows=[dict(row) for row in cursor.fetchmany(limit)]
    return {"columns":columns,"rows":rows,"row_count":len(rows)}

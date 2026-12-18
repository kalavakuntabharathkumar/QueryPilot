"""Conservative SQL checks before read-only execution."""
import re

BLOCKED=re.compile(r"\b(INSERT|UPDATE|DELETE|REPLACE|CREATE|ALTER|DROP|TRUNCATE|ATTACH|DETACH|PRAGMA|VACUUM|REINDEX|GRANT|REVOKE)\b",re.I)

def validate_sql(sql: str) -> str:
    if not isinstance(sql,str) or not sql.strip(): raise ValueError("SQL is empty")
    statement=sql.strip()
    # Permit one optional trailing semicolon, but reject statement chaining.
    body=statement[:-1] if statement.endswith(";") else statement
    if ";" in body: raise ValueError("Multiple SQL statements are not allowed")
    if BLOCKED.search(body): raise ValueError("Only read-only SELECT queries are allowed")
    if not re.match(r"^(SELECT|WITH)\b",body,re.I): raise ValueError("Query must start with SELECT or WITH")
    if "--" in body or "/*" in body or "*/" in body: raise ValueError("SQL comments are not accepted")
    if re.search(r"\bLIMIT\b",body,re.I): return body
    return body + " LIMIT 100"

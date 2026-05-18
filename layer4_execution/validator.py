# layer4_execution/validator.py
import re

FORBIDDEN_KEYWORDS = {
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER",
    "TRUNCATE", "CREATE", "GRANT", "REVOKE", "EXEC",
    "EXECUTE", "MERGE", "REPLACE", "CALL",
}

def validate_sql(sql: str) -> None:
    """Raises ValueError if SQL contains any forbidden keyword."""
    tokens = set(re.findall(r'\b\w+\b', sql.upper()))
    violations = tokens & FORBIDDEN_KEYWORDS
    if violations:
        raise ValueError(
            f"[SECURITY] SQL contains forbidden keyword(s): {violations}. "
            "Query rejected before execution."
        )
    if not re.search(r'\bSELECT\b', sql.upper()):
        raise ValueError("[SECURITY] SQL must start with SELECT. Query rejected.")
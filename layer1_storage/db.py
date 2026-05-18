# layer1_storage/db.py
import os
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Engine
from dotenv import load_dotenv

load_dotenv()

FORBIDDEN_STATEMENTS = {"INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE", "CREATE", "GRANT", "REVOKE"}

def _enforce_readonly(conn, cursor, statement, parameters, context, executemany):
    """SQLAlchemy before_cursor_execute event — hard stop on write ops."""
    first_word = statement.strip().split()[0].upper()
    if first_word in FORBIDDEN_STATEMENTS:
        raise PermissionError(
            f"[READONLY GUARD] Blocked statement: '{first_word}'. "
            "This engine is configured for read-only SELECT queries only."
        )

def get_engine(readonly: bool = True) -> Engine:
    db_url = (
        f"postgresql+psycopg2://"
        f"{os.getenv('DB_USER', 'analyst')}:"
        f"{os.getenv('DB_PASSWORD', 'analyst_pass')}@"
        f"{os.getenv('DB_HOST', 'localhost')}:"
        f"{os.getenv('DB_PORT', '5432')}/"
        f"{os.getenv('DB_NAME', 'business_db')}"
    )
    engine = create_engine(
        db_url,
        pool_pre_ping=True,         # Drops stale connections before use
        pool_size=5,
        max_overflow=10,
        echo=False,                 # Set True during debugging only
    )
    if readonly:
        event.listen(engine, "before_cursor_execute", _enforce_readonly)
    return engine


# Singleton — import this everywhere, don't re-create engines
readonly_engine = get_engine(readonly=True)
write_engine = get_engine(readonly=False)  # Used ONLY by seed.py




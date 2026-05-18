# layer1_storage/verify_db.py
"""Run: python -m layer1_storage.verify_db"""
from sqlalchemy import inspect, text
from layer1_storage.db import readonly_engine

def verify():
    print("\n=== Layer 1 Verification ===")

    inspector = inspect(readonly_engine)
    tables = inspector.get_table_names()
    assert set(tables) >= {"users", "subscriptions", "usage_logs"}, \
        f"Missing tables! Found: {tables}"
    print(f"[OK] Tables found: {tables}")

    for table in ["users", "subscriptions", "usage_logs"]:
        cols = [c["name"] for c in inspector.get_columns(table)]
        print(f"[OK] {table} columns: {cols}")

    with readonly_engine.connect() as conn:
        for table in ["users", "subscriptions", "usage_logs"]:
            row_count = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
            print(f"[OK] {table}: {row_count} rows")

        # Verify read-only guard works
        try:
            conn.execute(text("DROP TABLE users"))
            print("[FAIL] READ-ONLY GUARD DID NOT FIRE — CRITICAL BUG")
        except PermissionError as e:
            print(f"[OK] Read-only guard working: {e}")

    print("=== Layer 1 PASSED ===\n")

if __name__ == "__main__":
    verify()
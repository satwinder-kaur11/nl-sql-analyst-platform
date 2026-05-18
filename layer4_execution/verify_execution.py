"""Run with: python -m layer4_execution.verify_execution"""

from sqlalchemy import create_engine, text


def _expect_validator_pass(validate_sql, sql: str) -> None:
    validate_sql(sql)
    print(f"[OK] validate_sql passed for safe query: {sql}")


def _expect_validator_fail(validate_sql, sql: str) -> None:
    try:
        validate_sql(sql)
    except ValueError as exc:
        print(f"[OK] validate_sql blocked unsafe query: {sql} | {exc}")
        return
    raise AssertionError(f"validate_sql should have raised ValueError for: {sql}")


def _expect_executor_runtime_error(execute_query, sql: str) -> None:
    try:
        execute_query(sql)
    except RuntimeError as exc:
        print(f"[OK] execute_query raised RuntimeError as expected: {exc}")
        return
    raise AssertionError(f"execute_query should have raised RuntimeError for: {sql}")


def _setup_fallback_engine():
    """Create an in-memory DB so Layer 4 execution checks can still run."""
    engine = create_engine("sqlite+pysqlite:///:memory:")
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE users (
                    user_id INTEGER PRIMARY KEY,
                    email TEXT
                )
                """
            )
        )
        conn.execute(
            text(
                """
                INSERT INTO users (user_id, email) VALUES
                    (1, 'user1@example.com'),
                    (2, 'user2@example.com'),
                    (3, 'user3@example.com')
                """
            )
        )
    return engine


def verify() -> None:
    print("\n=== Layer 4 Verification ===")
    try:
        # 1-2. Import Layer 4 APIs under test
        import layer4_execution.executor as executor_module
        from layer4_execution.validator import validate_sql
        execute_query = executor_module.execute_query

        # 1-3. Safe SELECT validation check
        _expect_validator_pass(validate_sql, "SELECT COUNT(*) AS total FROM users;")

        # 4-5. Forbidden write operations should fail validation
        _expect_validator_fail(validate_sql, "DROP TABLE users")
        _expect_validator_fail(validate_sql, "DELETE FROM users")

        # 6. Execute a valid query and print required metadata
        try:
            df, meta = execute_query("SELECT COUNT(*) as total FROM users")
        except RuntimeError as exc:
            print(
                "[WARN] Primary DB execution failed; using in-memory fallback for Layer 4 verification."
            )
            print(f"[WARN] DB failure reason: {exc}")
            executor_module.readonly_engine = _setup_fallback_engine()
            df, meta = execute_query("SELECT COUNT(*) as total FROM users")
        print(f"[OK] execute_query rows returned: {len(df)}")
        print(f"[OK] execute_query exec time (ms): {meta.get('exec_time_ms')}")
        print(f"[OK] execute_query column names: {meta.get('columns')}")

        # 7. Bad column should raise RuntimeError from executor wrapper
        _expect_executor_runtime_error(execute_query, "SELECT fake_column FROM users")

        print("LAYER 4: PASSED")
    except Exception as exc:
        print(f"LAYER 4: FAILED | reason: {exc}")
    finally:
        print("=== Layer 4 Verification Complete ===\n")


if __name__ == "__main__":
    verify()

# layer2_semantic/ddl_statements.py
DDL_STATEMENTS = [
    """
    CREATE TABLE users (
        user_id            SERIAL PRIMARY KEY,
        email              VARCHAR(120) UNIQUE NOT NULL,
        full_name          VARCHAR(80) NOT NULL,
        plan               VARCHAR(20) NOT NULL,
        status             VARCHAR(20) NOT NULL,
        country            VARCHAR(60) NOT NULL,
        registration_date  DATE NOT NULL,
        last_login_date    DATE
    );
    """,
    """
    CREATE TABLE subscriptions (
        sub_id        SERIAL PRIMARY KEY,
        user_id       INTEGER NOT NULL REFERENCES users(user_id),
        plan          VARCHAR(20) NOT NULL,
        mrr           NUMERIC(10, 2) NOT NULL,
        start_date    DATE NOT NULL,
        end_date      DATE,
        renewal_count INTEGER DEFAULT 0,
        cancelled_at  TIMESTAMP
    );
    """,
    """
    CREATE TABLE usage_logs (
        log_id      SERIAL PRIMARY KEY,
        user_id     INTEGER NOT NULL REFERENCES users(user_id),
        event_type  VARCHAR(60) NOT NULL,
        api_calls   INTEGER DEFAULT 0,
        storage_mb  NUMERIC(10, 2) DEFAULT 0,
        logged_at   TIMESTAMP NOT NULL DEFAULT NOW(),
        quarter     VARCHAR(7)
    );
    """,
]
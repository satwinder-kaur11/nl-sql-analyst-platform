# layer1_storage/seed.py
"""
Run this ONCE to bootstrap the database.
Uses write_engine (not readonly_engine) intentionally.
"""
from sqlalchemy import text
from layer1_storage.db import write_engine
import random
from datetime import datetime, timedelta

SCHEMA_DDL = """
CREATE TABLE IF NOT EXISTS users (
    user_id       SERIAL PRIMARY KEY,
    email         VARCHAR(120) UNIQUE NOT NULL,
    full_name     VARCHAR(80) NOT NULL,
    plan          VARCHAR(20) NOT NULL CHECK (plan IN ('free','starter','pro','enterprise')),
    status        VARCHAR(20) NOT NULL CHECK (status IN ('active','inactive','churned','suspended')),
    country       VARCHAR(60) NOT NULL,
    registration_date  DATE NOT NULL,
    last_login_date    DATE
);

CREATE TABLE IF NOT EXISTS subscriptions (
    sub_id        SERIAL PRIMARY KEY,
    user_id       INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    plan          VARCHAR(20) NOT NULL,
    mrr           NUMERIC(10, 2) NOT NULL,   -- Monthly Recurring Revenue in USD
    start_date    DATE NOT NULL,
    end_date      DATE,                       -- NULL = still active
    renewal_count INTEGER DEFAULT 0,
    cancelled_at  TIMESTAMP
);

CREATE TABLE IF NOT EXISTS usage_logs (
    log_id        SERIAL PRIMARY KEY,
    user_id       INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    event_type    VARCHAR(60) NOT NULL,       -- e.g. 'api_call', 'export', 'dashboard_view'
    api_calls     INTEGER DEFAULT 0,
    storage_mb    NUMERIC(10, 2) DEFAULT 0,
    logged_at     TIMESTAMP NOT NULL DEFAULT NOW(),
    quarter       VARCHAR(7)                  -- e.g. '2024-Q1'
);
"""

PLANS = ['free', 'starter', 'pro', 'enterprise']
PLAN_MRR = {'free': 0, 'starter': 29, 'pro': 99, 'enterprise': 499}
STATUSES = ['active', 'active', 'active', 'inactive', 'churned', 'suspended']  # weighted
COUNTRIES = ['Netherlands', 'Germany', 'United States', 'United Kingdom', 'France', 'Canada', 'India']
EVENTS = ['api_call', 'api_call', 'api_call', 'export', 'dashboard_view', 'report_generate']

def random_date(start_year=2022, end_year=2024):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    return (start + timedelta(days=random.randint(0, (end - start).days))).date()

def seed():
    with write_engine.begin() as conn:
        conn.execute(text(SCHEMA_DDL))
        print("[seed] Schema created.")

        # Insert 50 users
        for i in range(1, 51):
            plan = random.choice(PLANS)
            status = random.choice(STATUSES)
            reg_date = random_date(2022, 2023)
            last_login = random_date(2023, 2024) if status == 'active' else None

            conn.execute(text("""
                INSERT INTO users (email, full_name, plan, status, country, registration_date, last_login_date)
                VALUES (:email, :name, :plan, :status, :country, :reg_date, :last_login)
                ON CONFLICT (email) DO NOTHING
            """), {
                "email": f"user{i}@example.com",
                "name": f"User Name {i}",
                "plan": plan,
                "status": status,
                "country": random.choice(COUNTRIES),
                "reg_date": reg_date,
                "last_login": last_login,
            })

            # 1-2 subscriptions per user
            for _ in range(random.randint(1, 2)):
                start_d = reg_date
                end_d = random_date(2023, 2024) if status in ('churned', 'inactive') else None
                conn.execute(text("""
                    INSERT INTO subscriptions (user_id, plan, mrr, start_date, end_date, renewal_count)
                    VALUES (:uid, :plan, :mrr, :start, :end, :renewals)
                """), {
                    "uid": i, "plan": plan,
                    "mrr": PLAN_MRR[plan] + random.uniform(-5, 20),
                    "start": start_d, "end": end_d,
                    "renewals": random.randint(0, 8),
                })

            # 3-10 usage log entries per user
            for _ in range(random.randint(3, 10)):
                log_date = random_date(2023, 2024)
                quarter = f"{log_date.year}-Q{(log_date.month - 1) // 3 + 1}"
                conn.execute(text("""
                    INSERT INTO usage_logs (user_id, event_type, api_calls, storage_mb, logged_at, quarter)
                    VALUES (:uid, :event, :calls, :storage, :logged, :quarter)
                """), {
                    "uid": i,
                    "event": random.choice(EVENTS),
                    "calls": random.randint(1, 500),
                    "storage": round(random.uniform(0.1, 200.0), 2),
                    "logged": datetime.combine(log_date, datetime.min.time()),
                    "quarter": quarter,
                })

        print("[seed] 50 users + subscriptions + usage_logs inserted.")

if __name__ == "__main__":
    seed()
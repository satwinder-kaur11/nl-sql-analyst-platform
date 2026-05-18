# layer2_semantic/golden_sql.py
GOLDEN_SQL = [
    {
        "question": "How many active users are on each plan?",
        "sql": """
            SELECT plan, COUNT(*) AS user_count
            FROM users
            WHERE status = 'active'
            GROUP BY plan
            ORDER BY user_count DESC;
        """
    },
    {
        "question": "What is the total MRR from active subscriptions?",
        "sql": """
            SELECT ROUND(SUM(mrr), 2) AS total_mrr
            FROM subscriptions
            WHERE end_date IS NULL;
        """
    },
    {
        "question": "Show me monthly active users by country for 2024",
        "sql": """
            SELECT u.country,
                   DATE_TRUNC('month', ul.logged_at) AS month,
                   COUNT(DISTINCT ul.user_id) AS active_users
            FROM usage_logs ul
            JOIN users u ON u.user_id = ul.user_id
            WHERE ul.logged_at >= '2024-01-01'
              AND ul.logged_at <  '2025-01-01'
              AND u.status = 'active'
            GROUP BY u.country, month
            ORDER BY month, active_users DESC;
        """
    },
    {
        "question": "Which users have churned in Q1 2024?",
        "sql": """
            SELECT u.user_id, u.email, u.full_name, u.plan, s.cancelled_at
            FROM users u
            JOIN subscriptions s ON s.user_id = u.user_id
            WHERE u.status = 'churned'
              AND s.cancelled_at >= '2024-01-01'
              AND s.cancelled_at <  '2024-04-01'
            ORDER BY s.cancelled_at;
        """
    },
    {
        "question": "What is the average API usage per user per quarter?",
        "sql": """
            SELECT quarter,
                   ROUND(AVG(api_calls), 1) AS avg_api_calls,
                   COUNT(DISTINCT user_id) AS users
            FROM usage_logs
            GROUP BY quarter
            ORDER BY quarter;
        """
    },
]
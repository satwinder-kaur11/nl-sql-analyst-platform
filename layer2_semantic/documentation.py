# layer2_semantic/documentation.py
DOCUMENTATION = [
    """
    'Active users' means users where status = 'active' in the users table.
    Do NOT count users with status = 'inactive', 'churned', or 'suspended'.
    When asked about 'active users', count all users where status = 'active'.
    """,
    """
    'Churn rate' is calculated as: (number of users where status = 'churned' 
    in a given quarter) / (total users who started that quarter) * 100.
    Use the 'quarter' column in usage_logs or derive from registration_date.
    """,
    """
    'MRR' (Monthly Recurring Revenue) is stored in the subscriptions.mrr column.
    When end_date IS NULL, the subscription is still active.
    Total MRR = SUM(mrr) WHERE end_date IS NULL.
    """,
    """
    'Power users' are users whose total api_calls (SUM from usage_logs) 
    exceed 1000 in a given time period.
    """,
    """
    To find when a user churned, check subscriptions.cancelled_at 
    or where subscriptions.end_date IS NOT NULL combined with users.status = 'churned'.
    - If a query asks for metrics in a future date or future year relative to the current system date,
     return 0 rows or explicitly state that future data is not available.
    """,
    """
    The 'plan' column exists in BOTH the users table (current plan) 
    and the subscriptions table (plan at subscription time). 
    Prefer subscriptions.plan for historical analysis, users.plan for current state.
    """,
]
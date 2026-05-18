# layer4_execution/healer.py
import google.generativeai as genai
import os
from layer3_inference.llm import _extract_sql, _extract_viz, generate_sql_and_viz
from layer4_execution.executor import execute_query


MAX_RETRIES = 2

def run_with_healing(question: str) -> dict:
    """
    Full pipeline: generate SQL → validate → execute → heal on error.
    Returns: { df, viz, sql, metrics, heal_attempts }
    """
    result = generate_sql_and_viz(question)
    sql = result["sql"]
    viz = result["viz"]
    metrics = result["metrics"]
    heal_attempts = 0

    for attempt in range(MAX_RETRIES + 1):
        try:
            df, exec_meta = execute_query(sql)
            return {
                "df": df,
                "viz": viz,
                "sql": sql,
                "metrics": {**metrics, **exec_meta},
                "heal_attempts": heal_attempts,
            }
        except Exception as db_error:
            if attempt == MAX_RETRIES:
                raise RuntimeError(
                    f"Query failed after {MAX_RETRIES} healing attempts.\n"
                    f"Last error: {db_error}"
                )
            heal_attempts += 1
            print(f"[HEAL] Attempt {heal_attempts}: sending error back to Gemini...")
            sql = _heal_sql(question, sql, str(db_error))

def _heal_sql(question: str, failed_sql: str, error_msg: str) -> str:
    model = genai.GenerativeModel("gemini-3.1-flash-lite")
    healing_prompt = f"""
The following PostgreSQL query was generated for this question: "{question}"

Query that FAILED:
{failed_sql}

Database error message:
{error_msg}

Please fix ONLY the SQL error. Return the corrected query inside <sql>...</sql> tags.
Do not change the query logic, only fix the syntax or column name error.
"""
    response = model.generate_content(healing_prompt)
    return _extract_sql(response.text)
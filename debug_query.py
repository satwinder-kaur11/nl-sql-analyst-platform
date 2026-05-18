import json

from layer3_inference.llm import generate_sql_and_viz
from layer4_execution.executor import execute_query
from layer4_execution.validator import validate_sql

SEPARATOR = "============================================================"

test_questions = [
    "How many active users are on each plan?",
    "Show me total MRR from active subscriptions",
    "Which users churned in 2024?",
    "What is the average API usage per quarter?",
]


def _as_bool_cache_hit(metrics: dict) -> bool:
    if not isinstance(metrics, dict):
        return False
    cache_hit = metrics.get("cache_hit")
    if isinstance(cache_hit, bool):
        return cache_hit
    return False


def _format_ms(value) -> str:
    try:
        return f"{float(value):.0f}"
    except (TypeError, ValueError):
        return "0"


def main() -> None:
    total = len(test_questions)
    passed = 0

    for question in test_questions:
        print(SEPARATOR)
        print(f"QUESTION: {question}")
        print(SEPARATOR)

        try:
            result = generate_sql_and_viz(question)
            sql = result.get("sql", "")
            viz = result.get("viz", {})
            metrics = result.get("metrics", {})

            latency_ms = _format_ms(metrics.get("latency_ms", 0))
            total_tokens = metrics.get("total_tokens", 0)
            cache_hit = _as_bool_cache_hit(metrics)

            print(f"[L3] Model latency: {latency_ms}ms")
            print(f"[L3] Total tokens: {total_tokens}")
            print(f"[L3] Cache hit: {cache_hit}")
            print("[L3] SQL:")
            print(f"  {sql}")
            print("[L3] Viz recipe:")
            print("  " + json.dumps(viz, indent=2).replace("\n", "\n  "))

            try:
                validate_sql(sql)
                print("[L4] Validation: PASSED - read-only SELECT query")
            except Exception as validation_error:
                print(f"[L4] Validation: FAILED - {validation_error}")
                raise

            df, exec_meta = execute_query(sql)
            rows = exec_meta.get("rows", len(df))
            exec_ms = _format_ms(exec_meta.get("exec_time_ms", 0))
            columns = exec_meta.get("columns", list(df.columns))

            print(f"[L4] Rows returned: {rows} in {exec_ms}ms")
            print(f"[L4] Columns: {columns}")
            print("[L4] Sample (first 2 rows):")
            print("  " + df.head(2).to_string(index=False).replace("\n", "\n  "))

            passed += 1
        except Exception as error:
            print(f"[FAILED] {error}")

    failed = total - passed
    print(f"\nPassed: {passed}/{total}")
    print(f"Failed: {failed}/{total}")


if __name__ == "__main__":
    main()

# layer3_inference/verify_inference.py
from layer3_inference.llm import generate_sql_and_viz

def verify():
    print("\n=== Layer 3 Verification ===")
    test_question = "How many active users are on each plan?"
    print(f"[test] Question: {test_question}")

    result = generate_sql_and_viz(test_question)

    print(f"[OK] SQL extracted:\n{result['sql']}")
    print(f"[OK] Viz recipe: {result['viz']}")
    print(f"[OK] Latency: {result['metrics']['latency_ms']:.0f}ms")
    print(f"[OK] Tokens used: {result['metrics']['total_tokens']}")

    assert "SELECT" in result["sql"].upper(), "SQL doesn't contain SELECT"
    assert "chart_type" in result["viz"], "Viz recipe missing chart_type"

    print("=== Layer 3 PASSED ===\n")

if __name__ == "__main__":
    verify()
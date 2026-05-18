import json
from pathlib import Path

LOG_PATH = Path("./logs/inference_log.jsonl")
PRO_PRICE_PER_MILLION = 3.50
FLASH_PRICE_PER_MILLION = 0.35


def _get_total_tokens(record: dict) -> int:
    total = record.get("total_tokens")
    if isinstance(total, (int, float)):
        return int(total)
    prompt = record.get("prompt_tokens", 0)
    response = record.get("response_tokens", 0)
    try:
        return int(prompt) + int(response)
    except (TypeError, ValueError):
        return 0


def _get_model_price(model_name: str | None) -> float:
    if isinstance(model_name, str) and "flash" in model_name.lower():
        return FLASH_PRICE_PER_MILLION
    return PRO_PRICE_PER_MILLION


def _truncate_question(text: str, limit: int = 50) -> str:
    if not isinstance(text, str):
        return ""
    if len(text) <= limit:
        return text
    return text[:47] + "..."


def _status(record: dict) -> str:
    if record.get("error"):
        return "ERR"
    if bool(record.get("cache_hit")):
        return "HIT"
    return "OK"


def _load_records(path: Path) -> list[dict]:
    records: list[dict] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(data, dict):
                records.append(data)
    return records


def main() -> None:
    if not LOG_PATH.exists():
        print("No queries logged yet. Run some questions through the app first.")
        return

    records = _load_records(LOG_PATH)
    if not records:
        print("No queries logged yet. Run some questions through the app first.")
        return

    total_calls = len(records)
    total_tokens = sum(_get_total_tokens(r) for r in records)
    total_cost = 0.0
    cache_hits = 0
    errors = 0
    latency_values: list[float] = []

    for record in records:
        tokens = _get_total_tokens(record)
        price_per_million = _get_model_price(record.get("model"))
        total_cost += (tokens / 1_000_000) * price_per_million

        if bool(record.get("cache_hit")):
            cache_hits += 1
        if record.get("error"):
            errors += 1

        latency = record.get("latency_ms", 0)
        try:
            latency_values.append(float(latency))
        except (TypeError, ValueError):
            latency_values.append(0.0)

    cache_pct = (cache_hits / total_calls) * 100 if total_calls else 0.0
    avg_latency = (sum(latency_values) / len(latency_values)) if latency_values else 0.0

    print(f"Total API calls: {total_calls}")
    print(f"Total tokens: {total_tokens}")
    print(f"Estimated cost (USD): ${total_cost:.6f}")
    print(f"Cache hits: {cache_hits} ({cache_pct:.2f}%)")
    print(f"Errors/failures: {errors}")
    print(f"Average latency (ms): {avg_latency:.2f}")

    print("\nLast 10 calls:")
    print(f"{'STATUS':<6} {'LATENCY_MS':>10} {'TOKENS':>8}  QUESTION")
    print("-" * 84)

    for record in records[-10:]:
        status = _status(record)
        latency = record.get("latency_ms", 0)
        tokens = _get_total_tokens(record)
        question = _truncate_question(record.get("question", ""))

        try:
            latency_fmt = f"{float(latency):.2f}"
        except (TypeError, ValueError):
            latency_fmt = "0.00"

        print(f"{status:<6} {latency_fmt:>10} {tokens:>8}  {question}")


if __name__ == "__main__":
    main()

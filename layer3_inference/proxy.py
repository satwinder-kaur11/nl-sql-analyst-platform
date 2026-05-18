# layer3_inference/proxy.py
import time
import json
import os
from datetime import datetime

LOG_PATH = os.getenv("PROXY_LOG_PATH", "./logs/inference_log.jsonl")

def log_inference(question: str, prompt_tokens: int, response_tokens: int,
                  latency_ms: float, raw_response: str, error: str = None):
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    record = {
        "timestamp": datetime.utcnow().isoformat(),
        "question": question[:200],
        "prompt_tokens": prompt_tokens,
        "response_tokens": response_tokens,
        "total_tokens": prompt_tokens + response_tokens,
        "latency_ms": round(latency_ms, 2),
        "error": error,
        "response_preview": raw_response[:300] if raw_response else None,
    }
    with open(LOG_PATH, "a") as f:
        f.write(json.dumps(record) + "\n")
    return record


class InferenceTimer:
    """Context manager to time and log every LLM call."""
    def __init__(self, question: str):
        self.question = question
        self.start = None

    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, *args):
        self.elapsed_ms = (time.perf_counter() - self.start) * 1000
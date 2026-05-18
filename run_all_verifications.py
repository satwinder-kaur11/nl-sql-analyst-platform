import subprocess
import sys

SEP = "=" * 42


def run_layer(label: str, module_name: str) -> tuple[str, str]:
    print(f"\nTesting {label}")
    print("-" * 42)

    cmd = [
        sys.executable,
        "-c",
        (
            "import importlib; "
            f"m = importlib.import_module('{module_name}'); "
            "m.verify()"
        ),
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    except Exception as exc:
        print(f"[FAILED] Exception while running {module_name}: {exc}")
        return "FAILED", str(exc)

    output = (result.stdout or "") + (result.stderr or "")
    if output.strip():
        print(output.rstrip())
    else:
        print("(no output)")

    upper_output = output.upper()
    if result.returncode != 0:
        reason = f"Process exited with code {result.returncode}"
        print(f"[FAILED] {reason}")
        return "FAILED", reason

    if "LAYER 1: FAILED" in upper_output or "LAYER 2: FAILED" in upper_output or "LAYER 3: FAILED" in upper_output or "LAYER 4: FAILED" in upper_output:
        reason = "Layer output reported failure."
        print(f"[FAILED] {reason}")
        return "FAILED", reason

    if "FAILED" in upper_output and "PASSED" not in upper_output:
        reason = "Layer output reported failure."
        print(f"[FAILED] {reason}")
        return "FAILED", reason

    print("[PASSED]")
    return "PASSED", ""


def main() -> int:
    statuses: dict[str, str] = {}

    status, _ = run_layer("Layer 1 (PostgreSQL)", "layer1_storage.verify_db")
    statuses["Layer 1 (PostgreSQL)"] = status

    status, _ = run_layer("Layer 2 (Vector store)", "layer2_semantic.verify_vectors")
    statuses["Layer 2 (Vector store)"] = status

    status, _ = run_layer("Layer 3 (Gemini LLM)", "layer3_inference.verify_inference")
    statuses["Layer 3 (Gemini LLM)"] = status

    status, _ = run_layer("Layer 4 (SQL execution)", "layer4_execution.verify_execution")
    statuses["Layer 4 (SQL execution)"] = status

    failed_count = sum(1 for s in statuses.values() if s == "FAILED")

    print(f"\n{SEP}")
    print("VERIFICATION SUMMARY")
    print(f"{SEP}")
    print(f"Layer 1 (PostgreSQL):     {statuses['Layer 1 (PostgreSQL)']}")
    print(f"Layer 2 (Vector store):   {statuses['Layer 2 (Vector store)']}")
    print(f"Layer 3 (Gemini LLM):     {statuses['Layer 3 (Gemini LLM)']}")
    print(f"Layer 4 (SQL execution):  {statuses['Layer 4 (SQL execution)']}")
    print(f"{SEP}")
    if failed_count == 0:
        print("Overall: READY TO RUN")
        return 0

    print(f"Overall: {failed_count} LAYER(S) FAILED")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

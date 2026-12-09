@'
import json
import os
import sys


def main():
    with open("perf/baseline.json", encoding="utf-8") as f:
        baseline_p95 = float(json.load(f)["p95_ms"])
    with open("perf/current.json", encoding="utf-8") as f:
        current_p95 = float(json.load(f)["p95_ms"])

    max_multiplier = float(os.getenv("PERF_MAX_MULTIPLIER", "1.35"))
    threshold = baseline_p95 * max_multiplier
    if current_p95 > threshold:
        pct = int(round((max_multiplier - 1.0) * 100))
        print(
            f"Performance gate FAILED: current p95 ({current_p95:.3f} ms) is more than "
            f"{pct}% worse than baseline ({baseline_p95:.3f} ms)"
        )
        sys.exit(1)

    print(
        f"Performance OK (baseline p95: {baseline_p95:.3f} ms, "
        f"current p95: {current_p95:.3f} ms)"
    )


if __name__ == "__main__":
    main()

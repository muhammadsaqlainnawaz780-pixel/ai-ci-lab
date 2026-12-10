import json
import sys


def main():
    with open("perf/baseline.json", encoding="utf-8") as f:
        baseline_p95 = float(json.load(f)["p95_ms"])
    with open("perf/current.json", encoding="utf-8") as f:
        current_p95 = float(json.load(f)["p95_ms"])

    threshold = baseline_p95 * 1.10
    if current_p95 > threshold:
        print(
            f"Performance gate FAILED: current p95 ({current_p95:.3f} ms) is more than "
            f"10% worse than baseline ({baseline_p95:.3f} ms)"
        )
        sys.exit(1)

    print(
        f"Performance OK (baseline p95: {baseline_p95:.3f} ms, "
        f"current p95: {current_p95:.3f} ms)"
    )


if __name__ == "__main__":
    main()

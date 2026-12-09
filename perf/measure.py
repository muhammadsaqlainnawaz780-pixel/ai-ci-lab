@'
import json
import sys
import time
from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]


def main():
    out_path = sys.argv[1]
    for _ in range(50):
        parse_orders(SAMPLE)

    durations_ms = []
    for _ in range(200):
        start = time.perf_counter()
        parse_orders(SAMPLE)
        end = time.perf_counter()
        durations_ms.append((end - start) * 1000.0)

    durations_ms.sort()
    idx = int(0.95 * len(durations_ms)) - 1
    p95_ms = durations_ms[max(0, idx)]

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"p95_ms": p95_ms}, f, indent=2)

    print(f"Wrote {out_path}: p95_ms={p95_ms:.3f}")


if __name__ == "__main__":
    main()

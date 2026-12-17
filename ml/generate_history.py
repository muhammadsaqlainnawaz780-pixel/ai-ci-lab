import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600

df = pd.DataFrame({
    "files_changed": rng.integers(1, 40, n),
    "lines_changed": rng.integers(5, 1500, n),
    "deps_updated": rng.integers(0, 8, n),
    "test_duration_trend": np.round(rng.normal(0.0, 0.35, n), 4),
    "author_recent_commits": rng.integers(0, 25, n),
})

score = (
    0.04 * df["files_changed"]
    + 0.0015 * df["lines_changed"]
    + 0.25 * df["deps_updated"]
    + 0.85 * df["test_duration_trend"]
    - 0.03 * df["author_recent_commits"]
    - 3.0
    + rng.normal(0.0, 0.2, n)
)
prob = 1.0 / (1.0 + np.exp(-score))
df["failed"] = (rng.random(n) < prob).astype(int)
df.to_csv("ml/build_history.csv", index=False)

tests = [f"test_{i}" for i in range(1, 6)]
fail_probs = [0.0, 0.02, 0.35, 0.42, 0.0]
rows = []
for t, p in zip(tests, fail_probs):
    for r in range(1, 21):
        outcome = "fail" if rng.random() < p else "pass"
        rows.append({"test": t, "run": r, "result": outcome})

pd.DataFrame(rows).to_csv("ml/test_runs.csv", index=False)

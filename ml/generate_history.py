import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600

df = pd.DataFrame({
    "files_changed": rng.integers(1, 40, n),
    "lines_changed": rng.integers(5, 1500, n),
    "deps_updated": rng.integers(0, 8, n),
})

score = (
    0.04 * df["files_changed"]
    + 0.0015 * df["lines_changed"]
    + 0.25 * df["deps_updated"]
    - 3.2
    + rng.normal(0, 0.5, n)
)
prob = 1.0 / (1.0 + np.exp(-score))
df["failed"] = (rng.random(n) < prob).astype(int)
df.to_csv("ml/build_history.csv", index=False)

tests = ["test_login", "test_checkout", "test_search", "test_flaky_api", "test_flaky_ui"]
fail_probs = {
    "test_login": 0.0,
    "test_checkout": 0.0,
    "test_search": 0.02,
    "test_flaky_api": 0.35,
    "test_flaky_ui": 0.42,
}

rows = []
for t in tests:
    p = fail_probs[t]
    for r in range(1, 21):
        result = "fail" if rng.random() < p else "pass"
        rows.append({"test": t, "run": r, "result": result})

pd.DataFrame(rows).to_csv("ml/test_runs.csv", index=False)
print("Generated ml/build_history.csv and ml/test_runs.csv")

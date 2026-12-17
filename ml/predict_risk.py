import os
import subprocess
import sys
import joblib
import numpy as np
import pandas as pd

DEFAULT_FEATURES = [
    "files_changed",
    "lines_changed",
    "deps_updated",
    "test_duration_trend",
    "author_recent_commits",
]


def diff_features(base):
    cmd = ["git", "diff", "--numstat", f"{base}...HEAD"]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    files_changed = 0
    lines_changed = 0
    deps_updated = 0

    for line in out.strip().splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        added, deleted, path = parts[0], parts[1], parts[2]
        files_changed += 1
        a_val = int(added) if added.isdigit() else 0
        d_val = int(deleted) if deleted.isdigit() else 0
        lines_changed += a_val + d_val
        if path.endswith("requirements.txt"):
            deps_updated += a_val

    try:
        recent_commits = int(
            subprocess.run(
                ["git", "rev-list", "--count", f"{base}..HEAD"],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
        )
    except Exception:
        recent_commits = 1

    duration_trend = round(min(1.5, files_changed * 0.02 + deps_updated * 0.1), 4)

    return {
        "files_changed": files_changed,
        "lines_changed": lines_changed,
        "deps_updated": deps_updated,
        "test_duration_trend": duration_trend,
        "author_recent_commits": recent_commits,
    }


base_ref = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
feats = diff_features(base_ref)

bundle = joblib.load("ml/model.joblib")
if isinstance(bundle, dict):
    model = bundle["model"]
    features = bundle.get("features", DEFAULT_FEATURES)
else:
    model = bundle
    features = DEFAULT_FEATURES

row = pd.DataFrame([{k: feats.get(k, 0) for k in features}])[features]
prob = float(model.predict_proba(row)[0][1])

if prob < 0.30:
    level = "LOW"
elif prob < 0.60:
    level = "MEDIUM"
else:
    level = "HIGH"

if hasattr(model, "coef_"):
    scores = np.abs(model.coef_[0] * row.iloc[0].to_numpy(dtype=float))
elif hasattr(model, "feature_importances_"):
    scores = model.feature_importances_ * row.iloc[0].to_numpy(dtype=float)
else:
    scores = row.iloc[0].to_numpy(dtype=float)

top_idx = np.argsort(scores)[::-1][:2]
reasons = [f"{features[i]}={row.iloc[0, i]}" for i in top_idx]

summary = (
    f"Build risk: {level} ({prob:.2f})\n"
    f"Top reasons: {', '.join(reasons)}\n"
)
print(summary.strip())

with open("risk_comment.md", "w", encoding="utf-8") as f:
    f.write(summary)

with open("risk_level.txt", "w", encoding="utf-8") as f:
    f.write(level + "\n")

gh_out = os.environ.get("GITHUB_OUTPUT")
if gh_out:
    with open(gh_out, "a", encoding="utf-8") as f:
        f.write(f"level={level}\n")

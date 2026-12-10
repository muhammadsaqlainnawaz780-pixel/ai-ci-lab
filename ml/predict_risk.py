import os
import subprocess
import sys
import joblib
import pandas as pd

FEATURES = ["files_changed", "lines_changed", "deps_updated"]


def diff_features(base):
    cmd = ["git", "diff", "--numstat", f"{base}...HEAD"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        proc = subprocess.run(["git", "diff", "--numstat", base], capture_output=True, text=True)
    output = proc.stdout if proc.returncode == 0 else ""

    files_changed = 0
    lines_changed = 0
    deps_updated = 0

    for line in output.splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        added_raw, deleted_raw, path = parts[0].strip(), parts[1].strip(), parts[2].strip()
        files_changed += 1
        added = int(added_raw) if added_raw.isdigit() else 0
        deleted = int(deleted_raw) if deleted_raw.isdigit() else 0
        lines_changed += added + deleted
        if path.endswith("requirements.txt"):
            deps_updated += added

    return {
        "files_changed": files_changed,
        "lines_changed": lines_changed,
        "deps_updated": deps_updated,
    }


def risk_level(prob):
    if prob < 0.30:
        return "LOW"
    if prob <= 0.60:
        return "MEDIUM"
    return "HIGH"


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
    feats = diff_features(base)
    model = joblib.load("ml/model.joblib")

    row = pd.DataFrame([[feats[f] for f in FEATURES]], columns=FEATURES)
    prob = float(model.predict_proba(row)[0][1])
    level = risk_level(prob)

    if hasattr(model, "coef_"):
        contributions = model.coef_[0] * row.iloc[0].to_numpy(dtype=float)
    else:
        contributions = row.iloc[0].to_numpy(dtype=float)

    ranked_indices = sorted(
        range(len(FEATURES)), key=lambda i: contributions[i], reverse=True
    )
    top_reasons = [
        f"{FEATURES[i]}={feats[FEATURES[i]]} (impact: {contributions[i]:.3f})"
        for i in ranked_indices[:2]
    ]

    summary_line = f"Build risk: {level} ({prob:.3f})"
    print(summary_line)
    print("Top reasons:", ", ".join(top_reasons))

    comment_lines = [
        f"### {summary_line}",
        "",
        f"- **Base ref:** `{base}`",
        f"- **Features:** `files_changed={feats['files_changed']}`, "
        f"`lines_changed={feats['lines_changed']}`, "
        f"`deps_updated={feats['deps_updated']}`",
        "- **Top reasons:**",
        f"  1. {top_reasons[0]}",
        f"  2. {top_reasons[1]}",
    ]
    with open("risk_comment.md", "w", encoding="utf-8") as f:
        f.write("\n".join(comment_lines) + "\n")

    with open("risk_level.txt", "w", encoding="utf-8") as f:
        f.write(f"{level}\n")

    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a", encoding="utf-8") as f:
            f.write(f"level={level}\n")


if __name__ == "__main__":
    main()

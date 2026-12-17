import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_score, recall_score
from sklearn.model_selection import train_test_split

OLD_FEATURES = ["files_changed", "lines_changed", "deps_updated"]
NEW_FEATURES = [
    "files_changed",
    "lines_changed",
    "deps_updated",
    "test_duration_trend",
    "author_recent_commits",
]

df = pd.read_csv("ml/build_history.csv")
y = df["failed"]


def evaluate_set(cols, tag):
    X = df[cols]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, stratify=y, random_state=42
    )
    results = {}
    models = {
        "Logistic Regression": LogisticRegression(max_iter=5000, random_state=42),
        "Random Forest": RandomForestClassifier(random_state=42),
    }
    for name, model in models.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
        prec = precision_score(y_test, pred, zero_division=0)
        rec = recall_score(y_test, pred, zero_division=0)
        far = fp / (fp + tn) if (fp + tn) > 0 else 0.0
        print(f"[{tag}] {name}: p={prec:.3f}, r={rec:.3f}, far={far:.3f}")
        results[name] = {
            "model": model,
            "precision": prec,
            "recall": rec,
            "far": far,
        }
    return results


before = evaluate_set(OLD_FEATURES, "before")
after = evaluate_set(NEW_FEATURES, "after")

best_name = max(
    after.keys(),
    key=lambda k: (after[k]["recall"] + after[k]["precision"] - after[k]["far"]),
)
best_model = after[best_name]["model"]

joblib.dump(
    {"model": best_model, "features": NEW_FEATURES, "model_name": best_name},
    "ml/model.joblib",
)

lines = [
    "# Model Comparison Before and After New Features",
    "",
    "| Model | Feature Set | Precision | Recall | False Alarm Rate |",
    "| --- | --- | --- | --- | --- |",
]
for m_name in ["Logistic Regression", "Random Forest"]:
    b = before[m_name]
    a = after[m_name]
    lines.append(
        f"| {m_name} | Before (3 feat) | "
        f"{b['precision']:.3f} | {b['recall']:.3f} | {b['far']:.3f} |"
    )
    lines.append(
        f"| {m_name} | After (5 feat) | "
        f"{a['precision']:.3f} | {a['recall']:.3f} | {a['far']:.3f} |"
    )

lines.extend([
    "",
    f"Selected {best_name} for ml/model.joblib for the best "
    "balance of precision, recall, and false alarm rate.",
])

with open("ml/metrics.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

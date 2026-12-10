import pandas as pd

df = pd.read_csv("ml/test_runs.csv").sort_values(["test", "run"])
df["fail"] = (df["result"] == "fail").astype(int)

rows = []
for name, g in df.groupby("test", sort=False):
    flips = int((g["fail"].diff().fillna(0) != 0).sum())
    rate = flips / (len(g) - 1) if len(g) > 1 else 0.0
    rows.append((name, rate, flips, len(g)))

rows.sort(key=lambda x: x[1], reverse=True)
for name, rate, flips, total in rows:
    print(f"{name}: flip_rate={rate:.2f} ({flips} flips in {total} runs)")

quarantine = [name for name, rate, _, _ in rows if rate >= 0.20]
with open("quarantine.txt", "w", encoding="utf-8") as f:
    for name in quarantine:
        f.write(f"{name}\n")

print("Quarantined:", quarantine)

import json, glob, csv
from collections import defaultdict

YEAR = "2026"
rows = []
for f in sorted(glob.glob("*.json")):
    with open(f, encoding="utf-8-sig") as fh:
        runs = json.load(fh).get("value", [])
    warn = "  <-- HIT LIMIT, re-pull in date ranges" if len(runs) >= 5000 else ""
    print(f"{f}: {len(runs)} runs{warn}")
    for r in runs:
        finished = (r.get("finishTime") or "")[:10]
        if r.get("result") != "succeeded" or not finished.startswith(YEAR):
            continue
        pipe = r["definition"]["name"]
        bn = r.get("buildNumber", "")
        rows.append({
            "person": (r.get("requestedFor") or {}).get("displayName", "Unknown"),
            "type": "PL1" if pipe.startswith("1") else "PL2" if pipe.startswith("2") else "Other",
            "pipeline": pipe,
            "instance": "_".join(bn.split("_")[:3]),
            "run_name": bn,
            "finished": finished,
        })

rows.sort(key=lambda x: x["finished"])
latest = {}
for x in rows:
    latest[(x["pipeline"], x["instance"])] = x
for x in rows:
    x["counted"] = "Y" if latest[(x["pipeline"], x["instance"])] is x else "N (rerun)"

print(f"{YEAR} successful runs: {len(rows)}  |  Earliest: {rows[0]['finished']}  Latest: {rows[-1]['finished']}")

with open("all_runs_2026.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

runs = defaultdict(lambda: defaultdict(int))
uniq = defaultdict(lambda: defaultdict(int))
for x in rows:
    if x["type"] == "Other":
        continue
    runs[x["person"]][x["type"]] += 1
    if x["counted"] == "Y":
        uniq[x["person"]][x["type"]] += 1

with open("summary_2026.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["Person", "PL1 runs", "PL1 unique instances",
                "PL2 runs", "PL2 unique instances", "Total runs", "Total unique"])
    for p in sorted(runs, key=lambda p: -sum(runs[p].values())):
        a, b = runs[p], uniq[p]
        w.writerow([p, a["PL1"], b["PL1"], a["PL2"], b["PL2"],
                    a["PL1"] + a["PL2"], b["PL1"] + b["PL2"]])

print("Done -> summary_2026.csv and all_runs_2026.csv")
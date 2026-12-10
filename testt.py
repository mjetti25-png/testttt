
import json
import csv
from pathlib import Path
from collections import defaultdict

YEAR = "2026"
folder = Path(__file__).resolve().parent

counts = defaultdict(lambda: {"PL1": 0, "PL2": 0})

# Read both pipeline files separately
for pipeline in ["PL1", "PL2"]:

    file = folder / f"{pipeline}.json"

    if not file.exists():
        print(f"WARNING: {file.name} not found.")
        continue

    with open(file, encoding="utf-8-sig") as fh:
        data = json.load(fh)
        runs = data["value"]

    successful = 0

    for run in runs:

        finished = run.get("finishTime") or ""

        # Count only successful runs in 2026
        if run.get("result") != "succeeded":
            continue

        if not finished.startswith(YEAR):
            continue

        person = (run.get("requestedFor") or {}).get(
            "displayName", "Unknown"
        )

        counts[person][pipeline] += 1
        successful += 1

    print(f"{file.name}: {len(runs)} records loaded")
    print(f"{pipeline}: {successful} successful runs")

    if len(runs) >= 5000:
        print(f"WARNING: {file.name} may have hit the API limit.")

# Generate the summary CSV
output = folder / f"summary_{YEAR}.csv"

with open(output, "w", newline="", encoding="utf-8-sig") as fh:

    writer = csv.writer(fh)
    writer.writerow(["Person", "PL1 Runs", "PL2 Runs"])

    for person in sorted(counts):
        writer.writerow([
            person,
            counts[person]["PL1"],
            counts[person]["PL2"]
        ])

print(f"Done! Output saved to {output.name}")

import json, glob
from collections import Counter

c = Counter()
for f in glob.glob("*.json"):
    with open(f, encoding="utf-8-sig") as fh:
        for r in json.load(fh).get("value", []):
            d = r["definition"]
            c[(d.get("id"), d.get("path", ""), d.get("name", ""))] += 1

print(f"{'ID':>7}  {'Runs':>5}  Folder / Pipeline")
for (pid, path, name), n in sorted(c.items(), key=lambda x: (x[0][1], x[0][2])):
    print(f"{pid:>7}  {n:>5}  {path} / {name}")

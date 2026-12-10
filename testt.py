import csv, glob, sys
from collections import defaultdict, Counter
from datetime import datetime, date

# ---- SETTINGS ----
FILE = ""            # leave "" to use the first .xlsx/.csv in this folder
SHEET = ""           # leave "" for the first sheet
INSTANCE_COL = "B"
PERSON_COL = "J"
DATE_COL = ""        # e.g. "F" to keep only 2026 rows; "" = count everything
YEAR = 2026
# ------------------

def col_idx(letter):
    n = 0
    for ch in letter.upper():
        n = n * 26 + ord(ch) - 64
    return n - 1

def read_rows(path):
    if path.lower().endswith(".csv"):
        with open(path, encoding="utf-8-sig", newline="") as fh:
            return [list(r) for r in csv.reader(fh)]
    try:
        import openpyxl
    except ImportError:
        sys.exit("openpyxl not installed. Run:  pip install openpyxl   "
                 "OR save the Excel file as CSV and put it in this folder.")
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[SHEET] if SHEET else wb.worksheets[0]
    return [list(r) for r in ws.iter_rows(values_only=True)]

def get_year(v):
    if isinstance(v, (datetime, date)):
        return v.year
    s = str(v or "").strip()
    for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%m/%d/%y", "%d-%b-%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s[:19] if "-" in s[:4] else s.split(" ")[0], fmt).year
        except ValueError:
            pass
    return None

path = FILE or next((f for f in sorted(glob.glob("*.xlsx")) + sorted(glob.glob("*.csv"))
                     if not f.startswith("~$") and not f.startswith("history_")), None)
if not path:
    sys.exit("No .xlsx or .csv file found in this folder.")
print("Reading:", path)

rows = read_rows(path)
ic, pc = col_idx(INSTANCE_COL), col_idx(PERSON_COL)
dc = col_idx(DATE_COL) if DATE_COL else None

# find the header row (first row whose column B says something like 'instance')
start = 0
for i, r in enumerate(rows[:20]):
    if len(r) > ic and "instance" in str(r[ic] or "").lower():
        start = i + 1
        break

per_person = Counter()
per_person_unique = defaultdict(set)
per_instance = defaultdict(list)
skipped_year = 0
for r in rows[start:]:
    r = list(r) + [None] * 30
    inst = str(r[ic] or "").strip()
    if not inst:
        continue
    if dc is not None and get_year(r[dc]) != YEAR:
        skipped_year += 1
        continue
    person = str(r[pc] or "").strip() or "Unassigned"
    per_person[person] += 1
    per_person_unique[person].add(inst)
    per_instance[inst].append(person)

total = sum(per_person.values())
with open("history_by_person.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["Person", "Rows worked (points)", "Unique instances", "% of total"])
    for p, n in per_person.most_common():
        w.writerow([p, n, len(per_person_unique[p]), f"{n / total:.1%}"])
    w.writerow([])
    w.writerow(["TOTAL", total, len(per_instance), "100%"])

with open("history_by_instance.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["Instance", "Times worked", "Engineers"])
    for inst, people in sorted(per_instance.items(), key=lambda x: -len(x[1])):
        w.writerow([inst, len(people), "; ".join(sorted(set(people)))])

print(f"Rows counted: {total} | People: {len(per_person)} | Unique instances: {len(per_instance)}")
if dc is not None:
    print(f"Rows skipped (not {YEAR} or no date): {skipped_year}")
print("Done -> history_by_person.csv and history_by_instance.csv")

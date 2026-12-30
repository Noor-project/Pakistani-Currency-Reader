
import csv
from pathlib import Path
from collections import Counter

with open("duplicate_report.csv", "r", encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

print("Total pairs in CSV:", len(rows))
print("\nPair types:")

counts = Counter(row.get("Type", "Unknown") for row in rows)
for pair_type, count in counts.items():
    print(f"{pair_type}: {count}")

print("\nNo files were changed.")

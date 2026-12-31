import csv
from pathlib import Path

report = Path("duplicate_report.csv")

if not report.exists():
    print("ERROR: duplicate_report.csv not found.")
    raise SystemExit

with report.open("r", newline="", encoding="utf-8-sig") as file:
    rows = list(csv.DictReader(file))

print(f"Flagged pairs: {len(rows)}")
print("=" * 80)

for number, row in enumerate(rows, start=1):
    print(f"\nPair {number}: {row['match_type']}")
    print(f"  Distance: {row['hash_distance']}")
    print(f"  Image 1: {row['image_1']}")
    print(f"  Class 1: {row['class_1']}")
    print(f"  Image 2: {row['image_2']}")
    print(f"  Class 2: {row['class_2']}")

print("\nReview complete. No images were changed.")
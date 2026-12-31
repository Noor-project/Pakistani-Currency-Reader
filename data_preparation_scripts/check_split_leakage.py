
import csv
from pathlib import Path

source = Path("currency_split_grouped")
report = Path("duplicate_report.csv")

def find_split(relative_path):
    parts = Path(relative_path).parts

    # Report paths start with currency_organized/<class>/<filename>.
    if len(parts) >= 3 and parts[0] == "currency_organized":
        relative_path = Path(*parts[1:])

    matches = []

    for split in ("train", "val", "test"):
        candidate = source / split / relative_path

        if candidate.exists():
            matches.append(split)

    return matches

leaks = []
checked = 0

with report.open("r", encoding="utf-8-sig", newline="") as file:
    reader = csv.reader(file)

    for row in reader:
        if len(row) < 6:
            continue

        try:
            int(row[4])
        except ValueError:
            continue

        first = row[0].replace("\\", "/")
        second = row[2].replace("\\", "/")

        first_splits = find_split(first)
        second_splits = find_split(second)

        # Both files must exist in the grouped split to compare.
        if first_splits and second_splits:
            checked += 1

            if not set(first_splits).intersection(second_splits):
                leaks.append((first, second, first_splits, second_splits))

print("Reported pairs checked:", checked)
print("Cross-split pairs found:", len(leaks))

for first, second, first_splits, second_splits in leaks:
    print("\nPOTENTIAL LEAKAGE:")
    print(first, "->", first_splits)
    print(second, "->", second_splits)

if not leaks:
    print("\nNo cross-split pairs found among the checked report entries.")

print("No files were changed.")

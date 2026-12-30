
import csv
import random
import shutil
from pathlib import Path

SOURCE = Path("currency_clean")
REPORT = Path("duplicate_report.csv")
OUTPUT = Path("currency_split_grouped")

random.seed(42)

if not SOURCE.exists() or not REPORT.exists():
    raise SystemExit("ERROR: currency_clean or duplicate_report.csv is missing.")

if OUTPUT.exists():
    raise SystemExit(
        "ERROR: currency_split_grouped already exists. "
        "Rename it before running again."
    )

# Collect every image in the clean dataset.
image_paths = sorted(
    path for path in SOURCE.rglob("*")
    if path.is_file()
    and path.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
)

if not image_paths:
    raise SystemExit("ERROR: No images found.")

# Map relative paths to actual files.
path_lookup = {
    str(path.relative_to(SOURCE)).replace("\\", "/"): path
    for path in image_paths
}

# Each image starts in its own group.
parent = {key: key for key in path_lookup}


def find(item):
    while parent[item] != item:
        parent[item] = parent[parent[item]]
        item = parent[item]
    return item


def union(first, second):
    root_a = find(first)
    root_b = find(second)

    if root_a != root_b:
        parent[root_b] = root_a


# Read the report and group pairs found by the duplicate scan.
pairs_used = 0

with REPORT.open("r", encoding="utf-8-sig", newline="") as file:
    reader = csv.reader(file)

    for row in reader:
        if len(row) < 6:
            continue

        # Ignore a possible header row.
        try:
            int(row[4])
        except ValueError:
            continue

        first = row[0].replace("\\", "/")
        second = row[2].replace("\\", "/")

        # Convert currency_organized paths to relative paths.
        prefix = "currency_organized/"

        if first.startswith(prefix):
            first = first[len(prefix):]
        if second.startswith(prefix):
            second = second[len(prefix):]

        # Exact duplicates already removed from currency_clean
        # may no longer have both files present. Skip those.
        if first in path_lookup and second in path_lookup:
            union(first, second)
            pairs_used += 1

# Collect connected images into groups.
groups = {}

for relative_path in path_lookup:
    root = find(relative_path)
    groups.setdefault(root, []).append(relative_path)

# Assign whole groups to splits, aiming for 70/15/15.
class_names = sorted(path_lookup.keys())
random.shuffle(class_names)

split_names = ["train", "val", "test"]
targets = {
    "train": 0.70,
    "val": 0.15,
    "test": 0.15,
}

split_groups = {name: [] for name in split_names}
split_counts = {name: 0 for name in split_names}
total_images = len(image_paths)

# Larger groups first; random tie-breaking is reproducible.
group_items = list(groups.values())
group_items.sort(key=len, reverse=True)

for group in group_items:
    chosen = min(
        split_names,
        key=lambda name: (
            split_counts[name] / (targets[name] * total_images)
        )
    )

    split_groups[chosen].append(group)
    split_counts[chosen] += len(group)

# Copy files without changing either source dataset.
for split_name, assigned_groups in split_groups.items():
    for group in assigned_groups:
        for relative_path in group:
            source_path = path_lookup[relative_path]
            destination = OUTPUT / split_name / relative_path

            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_path, destination)

print("\nGROUPED DATASET SPLIT COMPLETE")
print("Images:", total_images)
print("Near-duplicate report pairs grouped:", pairs_used)
print("Connected groups:", len(groups))

for split_name in split_names:
    print(f"{split_name}: {split_counts[split_name]} images")

print("\nClass counts per split:")
for split_name in split_names:
    print(f"\n{split_name}:")
    for class_folder in sorted(
        folder for folder in SOURCE.iterdir() if folder.is_dir()
    ):
        count = sum(
            1 for group in split_groups[split_name]
            for relative_path in group
            if relative_path.startswith(class_folder.name + "/")
        )
        print(f"  {class_folder.name}: {count}")

print("\nOutput:", OUTPUT.resolve())
print("Original and cleaned datasets were not changed.")
print("Verify class balance and split leakage before training.")

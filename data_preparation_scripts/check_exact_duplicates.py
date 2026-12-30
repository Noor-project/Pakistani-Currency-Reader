
import hashlib
from pathlib import Path
from collections import defaultdict

dataset_folder = Path("currency_organized")

hash_groups = defaultdict(list)

for image_path in dataset_folder.rglob("*"):
    if not image_path.is_file():
        continue

    try:
        file_hash = hashlib.sha256(image_path.read_bytes()).hexdigest()
        hash_groups[file_hash].append(image_path)
    except OSError as error:
        print(f"Could not read {image_path}: {error}")

duplicate_groups = [
    paths for paths in hash_groups.values()
    if len(paths) > 1
]

print("\nEXACT DUPLICATE FILE CHECK")
print("=" * 40)

if not duplicate_groups:
    print("No byte-identical duplicate files found.")
else:
    for number, paths in enumerate(duplicate_groups, start=1):
        print(f"\nDuplicate group {number}:")
        for path in paths:
            print(f"  {path}")

print("\nTotal exact duplicate groups:", len(duplicate_groups))
print("No files were deleted or changed.")

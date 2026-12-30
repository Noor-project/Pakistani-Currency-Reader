
from pathlib import Path

root = Path("currency_split_grouped")
splits = ["train", "val", "test"]
classes = [
    "10", "20", "50", "100",
    "500", "1000", "5000", "not_a_note"
]

if not root.exists():
    raise SystemExit("ERROR: currency_split_grouped was not found.")

grand_total = 0

print("DATASET SPLIT VERIFICATION")
print("=" * 45)

for split in splits:
    split_total = 0
    print(f"\n{split.upper()}")

    for class_name in classes:
        folder = root / split / class_name

        if not folder.exists():
            print(f"  {class_name}: MISSING FOLDER")
            continue

        count = sum(
            1 for path in folder.iterdir()
            if path.is_file()
            and path.suffix.lower() in {
                ".jpg", ".jpeg", ".png", ".bmp", ".webp"
            }
        )

        print(f"  {class_name}: {count}")
        split_total += count

    print(f"  TOTAL: {split_total}")
    grand_total += split_total

print("\nGRAND TOTAL:", grand_total)
print("Expected cleaned dataset total: 3889")

if grand_total != 3889:
    print("WARNING: Total differs from the expected image count.")
else:
    print("PASS: All 3889 images are accounted for.")

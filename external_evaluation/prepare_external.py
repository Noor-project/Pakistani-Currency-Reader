
from pathlib import Path
import hashlib
import shutil
import csv

# Dataset locations
PROJECT = Path(__file__).resolve().parent

SOURCE = Path(
    r"C:\Users\btwit\Downloads\archive (1)\Pakistani Currency Notes Dataset.v1-2kbase.yolov11\test"
)

MAIN = Path(
    r"C:\Users\btwit\Downloads\pakistan-image-currency-dataset\currency_clean"
)

EXTERNAL = PROJECT / "external"
REPORT = PROJECT / "external_preparation_report.csv"

# Roboflow class ID -> our trained model's folder name
CLASS_MAP = {
    0: "10",
    1: "100",
    2: "1000",
    3: "20",
    4: "50",
    5: "500",
    6: "5000",
}

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def sha256(path):
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


# Check required folders before doing anything
for folder in (SOURCE / "images", SOURCE / "labels", MAIN):
    if not folder.is_dir():
        raise SystemExit(f"Required folder not found: {folder}")

# Do not overwrite an existing external folder
if EXTERNAL.exists():
    raise SystemExit(
        f"The external folder already exists: {EXTERNAL}\n"
        "Rename or inspect it before running this script again."
    )

print("Indexing original dataset hashes...")

main_hashes = set()

for path in MAIN.rglob("*"):
    if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
        main_hashes.add(sha256(path))

print(f"Original images indexed: {len(main_hashes)}")

# Create all expected folders, including empty not_a_note
for folder_name in [
    "10", "20", "50", "100", "500", "1000", "5000", "not_a_note"
]:
    (EXTERNAL / folder_name).mkdir(parents=True, exist_ok=True)

images = sorted(
    path for path in (SOURCE / "images").iterdir()
    if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
)

rows = []
counts = {name: 0 for name in CLASS_MAP.values()}

excluded = {
    "missing_label": 0,
    "empty_label": 0,
    "mixed_classes": 0,
    "unsupported_class_75": 0,
    "exact_duplicate": 0,
    "other_invalid_label": 0,
}

seen_external_hashes = set()

for image_path in images:
    label_path = SOURCE / "labels" / f"{image_path.stem}.txt"

    if not label_path.is_file():
        excluded["missing_label"] += 1
        rows.append([image_path.name, "", "excluded", "Missing label"])
        continue

    lines = [
        line.strip()
        for line in label_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    if not lines:
        excluded["empty_label"] += 1
        rows.append([image_path.name, "", "excluded", "Empty label"])
        continue

    try:
        class_ids = set()

        for line in lines:
            parts = line.split()
            if len(parts) != 5:
                raise ValueError("Unexpected annotation format")

            class_ids.add(int(parts[0]))

    except (ValueError, IndexError):
        excluded["other_invalid_label"] += 1
        rows.append([image_path.name, "", "excluded", "Invalid label"])
        continue

    if len(class_ids) > 1:
        excluded["mixed_classes"] += 1
        rows.append([image_path.name, str(sorted(class_ids)),
                     "excluded", "Multiple denominations"])
        continue

    class_id = next(iter(class_ids))

    if class_id not in CLASS_MAP:
        excluded["unsupported_class_75"] += 1
        rows.append([image_path.name, str(class_id),
                     "excluded", "Unsupported denomination (Rs. 75)"])
        continue

    denomination = CLASS_MAP[class_id]
    image_hash = sha256(image_path)

    if image_hash in main_hashes:
        excluded["exact_duplicate"] += 1
        rows.append([image_path.name, denomination,
                     "excluded", "Exact match in original dataset"])
        continue

    if image_hash in seen_external_hashes:
        excluded["exact_duplicate"] += 1
        rows.append([image_path.name, denomination,
                     "excluded", "Duplicate within external dataset"])
        continue

    destination = EXTERNAL / denomination / image_path.name
    shutil.copy2(image_path, destination)

    seen_external_hashes.add(image_hash)
    counts[denomination] += 1

    rows.append([image_path.name, denomination, "copied", "Eligible image"])

with REPORT.open("w", newline="", encoding="utf-8-sig") as file:
    writer = csv.writer(file)
    writer.writerow(["filename", "class", "decision", "reason"])
    writer.writerows(rows)

print("\nExternal dataset preparation complete.")
print("\nCopied images by denomination:")

for denomination in ["10", "20", "50", "100", "500", "1000", "5000"]:
    print(f"  Rs. {denomination}: {counts[denomination]}")

print("  not_a_note: 0")

print("\nExcluded images:")
for reason, count in excluded.items():
    print(f"  {reason}: {count}")

print(f"\nTotal source images: {len(images)}")
print(f"Total copied: {sum(counts.values())}")
print(f"CSV report: {REPORT}")
print(f"External folder: {EXTERNAL}")
print("\nOriginal images and trained models were not modified.")

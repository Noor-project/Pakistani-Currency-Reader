from pathlib import Path
from PIL import Image
import imagehash
import csv
from itertools import combinations

DATASET = Path("currency_organized")
REPORT = Path("duplicate_report.csv")

if not DATASET.exists():
    print("ERROR: currency_organized folder not found.")
    raise SystemExit

# Calculate perceptual hashes for all images.
# Perceptual hashing helps identify visually similar images.
extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
images = []

print("Reading images and calculating perceptual hashes...")

for class_folder in sorted(DATASET.iterdir()):
    if not class_folder.is_dir():
        continue

    for path in sorted(class_folder.rglob("*")):
        if path.is_file() and path.suffix.lower() in extensions:
            try:
                with Image.open(path) as img:
                    phash = imagehash.phash(img.convert("RGB"))

                images.append({
                    "path": path,
                    "class_name": class_folder.name,
                    "hash": int(str(phash), 16),
                })
            except Exception as error:
                print(f"Could not read {path}: {error}")

print(f"Images scanned: {len(images)}")
print("Comparing images. This may take a few minutes...")

# Distance 0 means identical perceptual hashes.
# Distance <= 5 flags possible near-duplicates for review.
matches = []

for first, second in combinations(images, 2):
    distance = (first["hash"] ^ second["hash"]).bit_count()

    if distance <= 5:
        matches.append({
            "image_1": str(first["path"]),
            "class_1": first["class_name"],
            "image_2": str(second["path"]),
            "class_2": second["class_name"],
            "hash_distance": distance,
            "match_type": (
                "Exact perceptual hash"
                if distance == 0
                else "Possible near-duplicate"
            ),
        })

with REPORT.open("w", newline="", encoding="utf-8-sig") as file:
    columns = [
        "image_1", "class_1", "image_2",
        "class_2", "hash_distance", "match_type"
    ]
    writer = csv.DictWriter(file, fieldnames=columns)
    writer.writeheader()
    writer.writerows(matches)

exact = sum(row["hash_distance"] == 0 for row in matches)
near = len(matches) - exact

print("\nDuplicate scan complete.")
print("Total images scanned:", len(images))
print("Exact perceptual-hash matches:", exact)
print("Possible near-duplicate pairs:", near)
print("Report saved to:", REPORT.resolve())
print("No images were deleted or modified.")
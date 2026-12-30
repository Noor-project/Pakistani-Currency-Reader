
import random
import shutil
from pathlib import Path

# Dataset folders
source_folder = Path("currency_clean")
output_folder = Path("currency_split")

# Reproducible split
random.seed(42)

# Split ratios
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15

if not source_folder.exists():
    raise SystemExit("ERROR: currency_clean folder was not found.")

if output_folder.exists():
    raise SystemExit(
        "ERROR: currency_split already exists. "
        "Rename or inspect it before running this script again."
    )

# Get the eight class folders
class_folders = sorted(
    folder for folder in source_folder.iterdir()
    if folder.is_dir()
)

if len(class_folders) != 8:
    raise SystemExit(
        f"Expected 8 class folders, found {len(class_folders)}."
    )

# Check image extensions
image_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

for class_folder in class_folders:
    images = sorted(
        path for path in class_folder.iterdir()
        if path.is_file() and path.suffix.lower() in image_extensions
    )

    random.shuffle(images)

    total = len(images)
    train_end = int(total * TRAIN_RATIO)
    val_end = train_end + int(total * VAL_RATIO)

    split_images = {
        "train": images[:train_end],
        "val": images[train_end:val_end],
        "test": images[val_end:],
    }

    for split_name, selected_images in split_images.items():
        destination_folder = (
            output_folder / split_name / class_folder.name
        )
        destination_folder.mkdir(parents=True, exist_ok=True)

        for image_path in selected_images:
            shutil.copy2(
                image_path,
                destination_folder / image_path.name
            )

    print(
        f"{class_folder.name}: total={total}, "
        f"train={len(split_images['train'])}, "
        f"val={len(split_images['val'])}, "
        f"test={len(split_images['test'])}"
    )

print("\nDataset split completed.")
print("Output folder:", output_folder.resolve())
print("Original and cleaned datasets were not changed.")
print(
    "\nIMPORTANT: This is a preliminary random split. "
    "Near-duplicate groups have not yet been kept together."
)

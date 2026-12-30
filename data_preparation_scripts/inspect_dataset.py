from pathlib import Path
from PIL import Image
from collections import Counter

# Your extracted dataset folder
DATASET_PATH = Path("currencyDataset")

if not DATASET_PATH.exists():
    print("ERROR: currencyDataset folder was not found.")
    print("Make sure inspect_dataset.py is beside the currencyDataset folder.")
else:
    image_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
    total_images = 0
    unreadable_images = 0

    print("\nPAKISTANI CURRENCY DATASET INSPECTION")
    print("=" * 45)

    for folder in sorted(DATASET_PATH.iterdir()):
        if not folder.is_dir():
            continue

        images = [
            file for file in folder.rglob("*")
            if file.is_file() and file.suffix.lower() in image_extensions
        ]

        readable = 0

        for file in images:
            try:
                with Image.open(file) as image:
                    image.verify()
                readable += 1
            except Exception:
                unreadable_images += 1

        total_images += len(images)

        print(f"{folder.name:15} | Total: {len(images):5} | Readable: {readable:5}")

    print("=" * 45)
    print("Total images:", total_images)
    print("Unreadable images:", unreadable_images)
    print("\nInspection complete. No images were changed.")
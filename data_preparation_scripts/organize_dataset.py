from pathlib import Path
import shutil

# Original dataset: never modify these files
SOURCE = Path("currencyDataset")

# New organized copy
DESTINATION = Path("currency_organized")

if not SOURCE.exists():
    print("ERROR: currencyDataset folder not found.")
    raise SystemExit

if DESTINATION.exists():
    print("ERROR: currency_organized already exists.")
    print("Rename or remove that output folder before running again.")
    raise SystemExit

# Map the original folders to the required 8 classes
folder_mapping = {
    "10": ["10_front", "10_back"],
    "20": ["20_front", "20_back"],
    "50": ["50_front", "50_back"],
    "100": ["100_front", "100_back"],
    "500": ["500_front", "500_back"],
    "1000": ["1000_front", "1000_back"],
    "5000": ["5000_front", "5000_back"],
    "not_a_note": ["others"],
}

extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
DESTINATION.mkdir(parents=True)

for class_name, source_folders in folder_mapping.items():
    output_folder = DESTINATION / class_name
    output_folder.mkdir()

    copied = 0

    for source_name in source_folders:
        source_folder = SOURCE / source_name

        if not source_folder.exists():
            print(f"WARNING: Missing folder: {source_name}")
            continue

        for image_path in source_folder.rglob("*"):
            if image_path.is_file() and image_path.suffix.lower() in extensions:
                # Prefix the original folder name to avoid filename collisions
                new_name = f"{source_name}__{image_path.name}"
                destination_path = output_folder / new_name

                shutil.copy2(image_path, destination_path)
                copied += 1

    print(f"{class_name:12} : {copied} images")

print("\nOrganization complete!")
print("Original dataset remains unchanged.")
print("Organized dataset:", DESTINATION.resolve())
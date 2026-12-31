
import hashlib
import shutil
from pathlib import Path

source_folder = Path("currency_organized")
clean_folder = Path("currency_clean")

if not source_folder.exists():
    print("ERROR: currency_organized folder was not found.")
    raise SystemExit(1)

if clean_folder.exists():
    print("ERROR: currency_clean already exists.")
    print("Do not overwrite it. Tell me before continuing.")
    raise SystemExit(1)

seen_hashes = set()
copied_count = 0
skipped_count = 0

for image_path in sorted(source_folder.rglob("*")):
    if not image_path.is_file():
        continue

    try:
        file_hash = hashlib.sha256(image_path.read_bytes()).hexdigest()
    except OSError as error:
        print(f"Could not read {image_path}: {error}")
        continue

    if file_hash in seen_hashes:
        print(f"Skipping exact duplicate: {image_path}")
        skipped_count += 1
        continue

    seen_hashes.add(file_hash)

    relative_path = image_path.relative_to(source_folder)
    destination = clean_folder / relative_path
    destination.parent.mkdir(parents=True, exist_ok=True)

    shutil.copy2(image_path, destination)
    copied_count += 1

print("\nCLEANUP COMPLETE")
print(f"Images copied: {copied_count}")
print(f"Exact duplicate copies skipped: {skipped_count}")
print(f"Clean dataset: {clean_folder.resolve()}")
print("Original dataset files were not changed.")

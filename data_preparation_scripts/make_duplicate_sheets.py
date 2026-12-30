import csv
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path.cwd()
REPORT = ROOT / "duplicate_report.csv"
OUTPUT = ROOT / "duplicate_sheets"

OUTPUT.mkdir(exist_ok=True)

with REPORT.open("r", newline="", encoding="utf-8-sig") as file:
    pairs = list(csv.DictReader(file))

if not pairs:
    print("No flagged pairs found.")
    raise SystemExit

# Six pairs per sheet; each pair appears side by side.
pairs_per_sheet = 6
thumb_w, thumb_h = 220, 165
label_h = 42
row_h = thumb_h + label_h
margin = 12

for page_start in range(0, len(pairs), pairs_per_sheet):
    page_pairs = pairs[page_start:page_start + pairs_per_sheet]
    height = margin + len(page_pairs) * (row_h + margin)

    sheet = Image.new("RGB", (2 * thumb_w + 3 * margin, height), "white")
    draw = ImageDraw.Draw(sheet)

    for local_index, pair in enumerate(page_pairs):
        pair_number = page_start + local_index + 1
        y = margin + local_index * (row_h + margin)

        draw.text(
            (margin, y),
            f"Pair {pair_number} | Distance: {pair['hash_distance']}",
            fill="black"
        )

        for side, key in enumerate(("image_1", "image_2")):
            path = ROOT / pair[key]

            try:
                with Image.open(path) as original:
                    thumb = ImageOps.contain(
                        original.convert("RGB"), (thumb_w, thumb_h)
                    )
                x = margin + side * (thumb_w + margin)
                sheet.paste(thumb, (x, y + 20))
                draw.text(
                    (x, y + 20 + thumb_h),
                    pair["class_1"] if side == 0 else pair["class_2"],
                    fill="black"
                )
            except Exception as error:
                print(f"Could not display {path}: {error}")

    page_number = page_start // pairs_per_sheet + 1
    output_file = OUTPUT / f"duplicate_review_{page_number}.jpg"
    sheet.save(output_file, quality=90)
    print("Created:", output_file)

print("\nAll contact sheets created. No images were changed.")
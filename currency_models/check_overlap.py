from pathlib import Path
import numpy as np
from PIL import Image, ImageOps

def dhash(p):
    img = ImageOps.exif_transpose(Image.open(p)).convert("L").resize((17, 16))
    a = np.asarray(img, dtype=int)
    return (a[:, 1:] > a[:, :-1]).ravel()

def files(folder):
    return [p for p in Path(folder).rglob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]

main = [(p, dhash(p)) for p in files("currency_split_grouped")]
external = files("external")
print("main:", len(main), "external:", len(external))
assert main and external, "A folder is missing or empty"
found = 0
for e in files("external"):
    h = dhash(e)
    dist, match = min(((h != m).sum(), str(p)) for p, m in main)
    if dist <= 20:
        found += 1
        print(dist, e, "->", match)
print("possible copies:", found)
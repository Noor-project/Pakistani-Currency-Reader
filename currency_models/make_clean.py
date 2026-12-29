import re, shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps

def dhash(p):
    img = ImageOps.exif_transpose(Image.open(p)).convert("L").resize((17, 16))
    a = np.asarray(img, dtype=int)
    return (a[:, 1:] > a[:, :-1]).ravel()

def stamp(p):
    m = re.search(r"IMG\d{14}", p.name)
    return m.group() if m else None

main = [p for p in Path("currency_split_grouped").rglob("*.jpg")]
stamps = {stamp(p) for p in main} - {None}
hashes = [dhash(p) for p in main]
kept = 0
for e in Path("external").rglob("*.jpg"):
    h = dhash(e)
    if stamp(e) in stamps or min((h != m).sum() for m in hashes) <= 20:
        continue
    out = Path("external_clean") / e.parent.name
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy2(e, out / e.name)
    kept += 1
    print(e)
print("kept:", kept)
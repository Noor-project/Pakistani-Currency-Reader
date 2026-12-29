"""Shared settings. Training, testing and the app all prepare images the same way."""
import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
DATA = HERE / "currency_split_grouped"
OUT = HERE / "outputs"
CLASSES = ["10", "20", "50", "100", "500", "1000", "5000", "not_a_note"]
NOT_NOTE = CLASSES.index("not_a_note")
SIZE = 224


def prepare(source):
    """Path, file object, bytes, PIL image or RGB array -> 224x224 RGB uint8."""
    if isinstance(source, np.ndarray):
        img = Image.fromarray(source)
    elif isinstance(source, Image.Image):
        img = source
    else:
        if isinstance(source, (bytes, bytearray)):
            source = io.BytesIO(source)
        elif hasattr(source, "seek"):
            source.seek(0)
        img = Image.open(source)
    img = ImageOps.exif_transpose(img).convert("RGB")
    return np.asarray(img.resize((SIZE, SIZE), Image.BILINEAR), dtype=np.uint8)


def load_folder(folder):
    """Read folder/<class>/*.jpg. Returns images, labels, file paths."""
    images, labels, paths = [], [], []
    for index, name in enumerate(CLASSES):
        files = sorted(p for p in (Path(folder) / name).glob("*")
                       if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".webp"})
        for path in files:
            images.append(prepare(path))
            labels.append(index)
            paths.append(str(path))
        print(f"  {Path(folder).name}/{name}: {len(files)}")
    if not images:
        raise SystemExit(f"No images found in {folder}")
    print(f"  total: {len(images)}")
    return np.stack(images), np.array(labels), paths

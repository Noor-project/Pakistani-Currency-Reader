"""Reads a banknote photo and returns its value and confidence.

If model/model.onnx and model/config.json exist, B's real model is used.
Otherwise a fake model answers "Rs 100, 95% sure" so the app can be built first.
"""
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

VALUES = (10, 20, 50, 100, 500, 1000, 5000)
NOT_A_NOTE = ("not_a_note", "other")   # accepted names for the "no banknote" class
MODEL_DIR = Path(__file__).parent / "model"


@dataclass(frozen=True)
class Prediction:
    value: int | None   # None means "not a note"
    confidence: float   # 0 to 1
    threshold: float    # chosen by B on the validation set

    @property
    def is_note(self):
        return self.value is not None

    @property
    def is_sure(self):
        return self.is_note and self.confidence >= self.threshold


def is_blank(image):
    """True for a plain picture (one colour, covered lens, darkness). No model is needed
    to know that this is not a note, and a model can give a confident wrong answer on it."""
    small = np.asarray(image.convert("RGB").resize((32, 32), Image.Resampling.BOX), np.float32)
    low, high = np.percentile(small, [5, 95], axis=(0, 1))
    return bool((high - low).max() < 12)


def read(model, image):
    """What the app uses: the blank check first, then the model."""
    if is_blank(image):
        return Prediction(None, 1.0, model.threshold)
    return model.predict(image)


class FakeModel:
    is_fake = True

    def __init__(self, value=100, confidence=0.95, threshold=0.80):
        self.value, self.confidence, self.threshold = value, confidence, threshold

    def predict(self, image):
        return Prediction(self.value, self.confidence, self.threshold)


class OnnxModel:
    is_fake = False

    def __init__(self, folder=MODEL_DIR):
        import onnxruntime as ort
        folder = Path(folder)
        cfg = json.loads((folder / "config.json").read_text(encoding="utf-8"))
        self.labels = [str(label) for label in cfg["labels"]]
        for label in self.labels:
            if label not in NOT_A_NOTE and (not label.isdigit() or int(label) not in VALUES):
                raise ValueError(f"Unknown label in config.json: {label}")
        self.threshold = float(cfg["threshold"])
        self.size = int(cfg["image_size"])
        self.layout = cfg["layout"]
        self.pixels = cfg["pixels"]
        self.output = cfg["output"]
        if self.layout not in ("NCHW", "NHWC"):
            raise ValueError("layout must be NCHW or NHWC")
        if self.pixels not in ("imagenet", "0-1", "0-255"):
            raise ValueError("pixels must be imagenet, 0-1 or 0-255")
        if self.output not in ("logits", "probabilities"):
            raise ValueError("output must be logits or probabilities")
        self.session = ort.InferenceSession(
            str(folder / "model.onnx"), providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name

    def prepare(self, image):
        # Phone photos store rotation separately, so apply it first.
        image = ImageOps.exif_transpose(image).convert("RGB")
        image = image.resize((self.size, self.size), Image.Resampling.BILINEAR)
        x = np.asarray(image, dtype=np.float32)
        if self.pixels != "0-255":
            x = x / 255.0
        if self.pixels == "imagenet":
            x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array(
                [0.229, 0.224, 0.225], np.float32)
        if self.layout == "NCHW":
            x = x.transpose(2, 0, 1)
        return x[None]

    def predict(self, image):
        scores = self.session.run(None, {self.input_name: self.prepare(image)})[0][0]
        if len(scores) != len(self.labels):
            raise ValueError(
                f"Model gives {len(scores)} scores but config.json has {len(self.labels)} labels")
        if self.output == "logits":
            scores = np.exp(scores - scores.max())
            scores = scores / scores.sum()
        best = int(np.argmax(scores))
        label = self.labels[best]
        value = None if label in NOT_A_NOTE else int(label)
        return Prediction(value, float(scores[best]), self.threshold)


def real_model_exists(folder=MODEL_DIR):
    return (Path(folder) / "model.onnx").exists() and (Path(folder) / "config.json").exists()

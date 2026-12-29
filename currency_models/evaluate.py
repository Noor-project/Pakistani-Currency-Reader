"""Score both models.
  python evaluate.py              chooses the threshold on val, then scores test
  python evaluate.py FOLDER       scores another folder with the saved threshold
"""
import json
import sys
import time
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score,
                             confusion_matrix, f1_score, recall_score)

from common import CLASSES, DATA, NOT_NOTE, OUT, load_folder
from features import features

LIMIT = 0.01  # accept at most 1% wrong amounts on validation
LABELS = range(len(CLASSES))


def wrong_rate(y, pred, conf, t):
    """Share of all images where the app would SAY a wrong amount."""
    return np.mean((conf >= t) & (pred != NOT_NOTE) & (pred != y))


def predict(model, x):
    p = model.predict(x.astype("float32"), batch_size=32, verbose=0)
    return p.argmax(1), p.max(1)


external = Path(sys.argv[1]) if len(sys.argv) > 1 else None
name = external.name if external else "test"
model = tf.keras.models.load_model(OUT / "mobilenet.keras")
svm = joblib.load(OUT / "svm.joblib")

if external:
    threshold = json.loads((OUT / "model_info.json").read_text())["threshold"]
else:
    x_val, y_val, _ = load_folder(DATA / "val")
    pred, conf = predict(model, x_val)
    grid = np.arange(50, 100) / 100
    good = [t for t in grid if wrong_rate(y_val, pred, conf, t) <= LIMIT]
    threshold = float(good[0]) if good else 0.99
    (OUT / "model_info.json").write_text(
        json.dumps({"classes": CLASSES, "threshold": threshold}, indent=2))

x, y, paths = load_folder(external or DATA / "test")
present = sorted(set(y))
report = [f"Scored on: {name} ({len(y)} images)", f"Threshold: {threshold:.2f}"]

for title in ("SVM", "MobileNetV3"):
    if title == "SVM":
        pred = svm.predict(np.array([features(i) for i in x]))
        conf = np.ones(len(y))  # baseline has no retake rule
    else:
        pred, conf = predict(model, x)
    sample = x[:50]
    with tf.device("/CPU:0"):
        if title == "MobileNetV3":
            model(sample[:1].astype("float32"), training=False)  # warm-up
        start = time.perf_counter()
        for image in sample:
            if title == "SVM":
                svm.predict(features(image)[None])
            else:
                model(image[None].astype("float32"), training=False)
    ms = 1000 * (time.perf_counter() - start) / len(sample)

    recall = recall_score(y, pred, labels=LABELS, average=None, zero_division=0)
    report += [
        "", title,
        f"  accuracy: {accuracy_score(y, pred):.4f}",
        f"  macro F1: {f1_score(y, pred, labels=present, average='macro', zero_division=0):.4f}",
        f"  wrong-value rate, no threshold: {wrong_rate(y, pred, conf, 0):.4f}",
        f"  CPU time per image: {ms:.0f} ms",
        "  recall: " + ", ".join(f"{CLASSES[i]}={recall[i]:.3f}" for i in present),
    ]
    if title == "MobileNetV3":
        report += [
            f"  wrong-value rate at threshold: {wrong_rate(y, pred, conf, threshold):.4f}",
            f"  retake rate at threshold: {np.mean(conf < threshold):.4f}",
        ]

    shown = ConfusionMatrixDisplay(confusion_matrix(y, pred, labels=LABELS),
                                   display_labels=CLASSES)
    shown.plot(xticks_rotation=45, colorbar=False)
    plt.title(f"{title} on {name}")
    plt.tight_layout()
    plt.savefig(OUT / f"confusion_{title}_{name}.png", dpi=200)
    plt.close()

    wrong = [f"{paths[i]},{CLASSES[y[i]]},{CLASSES[pred[i]]},{conf[i]:.3f}"
             for i in np.where(pred != y)[0]]
    (OUT / f"errors_{title}_{name}.csv").write_text(
        "\n".join(["file,true,predicted,confidence"] + wrong), encoding="utf-8")

# Safety graph (pred and conf are MobileNetV3's here)
ts = np.linspace(0, 1, 101)
plt.plot([100 * np.mean(conf < t) for t in ts],
         [100 * wrong_rate(y, pred, conf, t) for t in ts])
plt.scatter(100 * np.mean(conf < threshold),
            100 * wrong_rate(y, pred, conf, threshold), label="chosen threshold")
plt.xlabel("Retake requested (% of images)")
plt.ylabel("Wrong amount spoken (% of images)")
plt.title(f"Safety graph on {name}")
plt.legend()
plt.tight_layout()
plt.savefig(OUT / f"safety_{name}.png", dpi=200)

text = "\n".join(report)
(OUT / f"results_{name}.txt").write_text(text, encoding="utf-8")
print("\n" + text)

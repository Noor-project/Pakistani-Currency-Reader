"""For the app (Member C):

    from classify import classify_note, THRESHOLD
    label, confidence = classify_note(uploaded_file)
    if label == "not_a_note" or confidence < THRESHOLD: ask for a retake
"""
import json

import tensorflow as tf

from common import OUT, prepare

_info = json.loads((OUT / "model_info.json").read_text())
CLASSES, THRESHOLD = _info["classes"], _info["threshold"]
_model = tf.keras.models.load_model(OUT / "mobilenet.keras")


_run = tf.function(lambda x: _model(x, training=False))


def classify_note(image):
    """image: path, uploaded file, bytes, PIL image or RGB array."""
    probs = _run(tf.constant(prepare(image)[None], tf.float32)).numpy()[0]
    best = int(probs.argmax())
    return CLASSES[best], float(probs[best])
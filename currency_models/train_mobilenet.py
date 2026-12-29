"""Fine-tune MobileNetV3: new last layer first, then the last blocks."""
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers

from common import CLASSES, DATA, OUT, SIZE, load_folder

tf.keras.utils.set_random_seed(42)
BATCH = 32

x_train, y_train, _ = load_folder(DATA / "train")
x_val, y_val, _ = load_folder(DATA / "val")

# Augmentation: small rotation, crop, dim light, mild blur (training images only)
augment = tf.keras.Sequential([
    layers.RandomRotation(0.05),
    layers.RandomZoom((-0.25, 0.0)),
    layers.RandomBrightness((-0.4, 0.1), value_range=(0, 255)),
])


def change(images, labels):
    images = augment(tf.cast(images, tf.float32), training=True)
    blurred = tf.nn.avg_pool2d(images, 3, 1, "SAME")
    pick = tf.random.uniform((tf.shape(images)[0], 1, 1, 1)) < 0.3
    return tf.where(pick, blurred, images), labels


train_ds = (tf.data.Dataset.from_tensor_slices((x_train, y_train))
            .shuffle(len(x_train)).batch(BATCH).map(change))
val_ds = tf.data.Dataset.from_tensor_slices(
    (x_val.astype("float32"), y_val)).batch(BATCH)

# not_a_note has fewer images, so it gets more weight
counts = np.bincount(y_train, minlength=len(CLASSES))
weights = {i: len(y_train) / (len(CLASSES) * n) for i, n in enumerate(counts) if n}

base = tf.keras.applications.MobileNetV3Large(
    input_shape=(SIZE, SIZE, 3), include_top=False,
    weights="imagenet", pooling="avg")
base.trainable = False
inputs = tf.keras.Input((SIZE, SIZE, 3))  # RGB, pixels 0-255
x = base(inputs, training=False)          # keeps batch-norm statistics fixed
x = layers.Dropout(0.2)(x)
outputs = layers.Dense(len(CLASSES), activation="softmax")(x)
model = tf.keras.Model(inputs, outputs)

OUT.mkdir(exist_ok=True)


def fit(rate, epochs, best_so_far=None):
    model.compile(optimizer=tf.keras.optimizers.Adam(rate),
                  loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    save = tf.keras.callbacks.ModelCheckpoint(
        str(OUT / "mobilenet.keras"), save_best_only=True,
        initial_value_threshold=best_so_far)
    stop = tf.keras.callbacks.EarlyStopping(patience=3)
    history = model.fit(train_ds, validation_data=val_ds, epochs=epochs,
                        class_weight=weights, callbacks=[save, stop])
    return min(history.history["val_loss"])


print("Stage 1: new last layer only")
best = fit(1e-3, 8)

print("Stage 2: fine-tune the last layers")
model.load_weights(OUT / "mobilenet.keras")
base.trainable = True
for layer in base.layers[:-30]:
    layer.trainable = False
fit(1e-5, 10, best)
print("Saved outputs/mobilenet.keras")

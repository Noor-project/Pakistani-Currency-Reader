# The trained model

- `model.onnx`: the team's MobileNetV3Large, converted from `mobilenet.keras`. On test images both
  versions gave the same answers, so TensorFlow is not needed to run the app.
- `config.json`: class order and threshold copied from the team's `model_info.json`.

## If the model is trained again

Convert the new `mobilenet.keras` on the computer that has TensorFlow
(`pip install tf2onnx onnx`), then replace `model.onnx`:

```python
import tensorflow as tf, tf2onnx
model = tf.keras.models.load_model("outputs/mobilenet.keras")
run = tf.function(lambda x: model(x, training=False),
                  input_signature=[tf.TensorSpec([None, 224, 224, 3], tf.float32)])
tf2onnx.convert.from_function(run, input_signature=run.input_signature, opset=17,
                              output_path="model.onnx")
```

Copy the new threshold and, if it changed, the class order from `model_info.json` to `config.json`.
Wrong class order gives wrong amounts without any error, so then run
`python check_setup.py path/to/test/photos`.

| Setting | Meaning |
|---|---|
| labels | Class names in the exact order used in training |
| threshold | Minimum confidence for speaking a value |
| layout, pixels | `NHWC` and `0-255`: this Keras model does its own scaling |
| output | `probabilities`: the model ends with softmax |

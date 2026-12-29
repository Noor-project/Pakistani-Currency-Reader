<div align="center">

# 💵 Pakistani Currency Reader

**Helping blind and low-vision people identify Pakistani banknotes**

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.22-orange?logo=tensorflow&logoColor=white)
![Model](https://img.shields.io/badge/Model-MobileNetV3-green)
![Status](https://img.shields.io/badge/Status-Prototype-yellow)

`Rs 10` · `Rs 20` · `Rs 50` · `Rs 100` · `Rs 500` · `Rs 1000` · `Rs 5000` · `Not a note`

</div>

> ⚠️ **Prototype only. Do not rely on it for real money.**
> It has not been tested with blind users and does not detect fake notes.

---

## 🧠 How it works

```mermaid
flowchart LR
    A[📷 Photo] --> B[Resize to 224×224] --> C[MobileNetV3]
    C --> D{Note, with confidence ≥ 0.70?}
    D -- Yes --> E[Return value]
    D -- No --> F[Ask for retake]
```

| | Model | Role |
|---|---|---|
| 🥇 | **MobileNetV3-Large**, fine-tuned from ImageNet | Main model |
| 📏 | **SVM** on colour histogram + HOG | Baseline |

---

## 📊 Results

### Test split: 584 images

| Metric | SVM | MobileNetV3 |
|---|:---:|:---:|
| Accuracy | 58.4% | **96.6%** |
| Macro F1 | 0.600 | **0.966** |
| Wrong amount | 40.2% | **1.7%** |
| Retake requested | no retake rule | 5.5% |

### Second dataset, overlaps removed: 28 images

| Metric | SVM | MobileNetV3 |
|---|:---:|:---:|
| Accuracy | 28.6% | **75.0%** |
| Macro F1 | 0.264 | **0.736** |
| Wrong amount | 57.1% | **21.4%** |

172 of the 200 usable images in the second set (Pakistani Currency Notes Dataset,
CC BY 4.0) were copies of our main data, so they were removed.

<div align="center">
<img src="currency_models/outputs/confusion_MobileNetV3_test.png" width="48%" alt="Confusion matrix on test split">
<img src="currency_models/outputs/safety_test.png" width="48%" alt="Safety graph on test split">
</div>

---

## 🚧 Limitations

- On the 28 other photos, about **1 in 5** got a wrong amount. The sample is very small.
- The main data has few physical notes, so the test score is probably optimistic.
- Rs 500 was weak on the other photos (3 of 7 correct).
- One non-note in the test split was read as Rs 50 with 97% confidence.
- One prediction took about 1.3 seconds on our laptop.

---

## 🚀 Setup

```bash
cd currency_models
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install tensorflow==2.22.1 scikit-learn==1.10.0 scikit-image opencv-python matplotlib pillow
```

The trained model is in `outputs/`. Use it like this:

```python
from classify import classify_note, THRESHOLD

label, confidence = classify_note("photo.jpg")
if label == "not_a_note" or confidence < THRESHOLD:
    print("Please take another photo")
else:
    print(f"Rs {label}")
```

To retrain, put the images in `currency_split_grouped/{train,val,test}/<class>/`, then run
`train_svm.py`, `train_mobilenet.py` and `evaluate.py`.

---

## 📁 Files in `currency_models/`

| File | Purpose |
|---|---|
| `common.py` | Shared image preparation |
| `features.py` | SVM features |
| `train_svm.py` · `train_mobilenet.py` | Training |
| `evaluate.py` | Metrics and graphs |
| `classify.py` | Prediction function for the app |
| `check_overlap.py` · `make_clean.py` | Find and remove duplicate photos |

---

## 📚 Data and prior work

- **Main data:** Pakistan Image Currency Dataset by Rafay Qayyum (Kaggle, listed CC0),
  downloaded from the [copy in the boltanote release](https://github.com/Hassan-Ali-Mehdi-3024/boltanote/releases/download/v1.0/pakistan-image-currency-dataset.zip).
  Split: 2,721 train, 584 validation, 584 test.
- **Prior work:** [boltanote](https://github.com/Hassan-Ali-Mehdi-3024/boltanote) by Hassan Ali Mehdi
  already identifies and speaks these notes. We do not claim to be first and do not use its code or weights.

---

## 👥 Team

| Member | Work |
|---|---|
| **Minahal Fatima** (23-NTU-CS-1050) | Data preparation and external test |
| **Noor Fatima** (23-NTU-CS-1083) | Models |
| **Khadija Seemab** (23-NTU-CS-1041) | App and agent |

<div align="center">

🎓 National Textile University, Faisalabad

</div>

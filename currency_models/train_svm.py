"""Train the SVM baseline. C is chosen on validation data only."""
import joblib
import numpy as np
from sklearn.metrics import f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from common import DATA, OUT, load_folder
from features import features

x_train, y_train, _ = load_folder(DATA / "train")
x_val, y_val, _ = load_folder(DATA / "val")
f_train = np.array([features(i) for i in x_train])
f_val = np.array([features(i) for i in x_val])

best = None
for c in (1, 10):
    model = make_pipeline(StandardScaler(), SVC(C=c, class_weight="balanced"))
    model.fit(f_train, y_train)
    score = f1_score(y_val, model.predict(f_val), average="macro")
    print(f"C={c}: validation macro F1 = {score:.4f}")
    if best is None or score > best[0]:
        best = (score, model)

OUT.mkdir(exist_ok=True)
joblib.dump(best[1], OUT / "svm.joblib")
print("Saved outputs/svm.joblib")

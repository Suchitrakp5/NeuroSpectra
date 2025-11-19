import os
import numpy as np
import joblib
from utils.preprocess import load_edf, extract_features_from_raw
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report

BASE_DIR = r"data\BCIAUT_P300\SBJ01\S01\Train"
EDF_DIR = os.path.join(BASE_DIR, "edf_files")
LABEL_FILE = os.path.join(BASE_DIR, "trainLabels.txt")

labels = np.loadtxt(LABEL_FILE, dtype=int)
print(f"Loaded {len(labels)} labels")

X, y = [], []
edf_files = sorted(os.listdir(EDF_DIR))

for i, f in enumerate(edf_files):
    path = os.path.join(EDF_DIR, f)
    raw = load_edf(path, resample_sfreq=250)
    feats = extract_features_from_raw(raw)
    if len(feats) == 0:
        continue
    X.append(feats[0])
    y.append(labels[i % len(labels)])

X = np.array(X)
y = np.array(y)
print("X shape:", X.shape, "y shape:", y.shape)

# Scaling
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Split
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42, stratify=y
)

# RandomForest + GridSearch for better tuning
params = {
    "n_estimators": [200, 400],
    "max_depth": [10, 20, None],
    "min_samples_split": [2, 5],
    "min_samples_leaf": [1, 2]
}

clf = GridSearchCV(
    RandomForestClassifier(random_state=42),
    param_grid=params,
    cv=3,
    n_jobs=-1,
    verbose=1
)
clf.fit(X_train, y_train)
best_model = clf.best_estimator_

# Evaluate
y_pred = best_model.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"✅ Final Accuracy: {acc*100:.2f}%")
print(classification_report(y_test, y_pred))

# Save model
model_dir = os.path.join(os.path.dirname(__file__), "model")
os.makedirs(model_dir, exist_ok=True)
model_path = os.path.join(model_dir, "autism_model.pkl")
joblib.dump({"model": best_model, "scaler": scaler, "accuracy": acc}, model_path)
print(f"✅ Model saved at {model_path}")

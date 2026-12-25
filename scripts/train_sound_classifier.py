import pandas as pd
import numpy as np
import os
import pickle
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report

script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
features_dir = os.path.join(script_dir, "features")
dataset_path = os.path.join(features_dir, "dataset.csv")

N_MFCC = 20

# --- Load the saved dataset ---
data = pd.read_csv(dataset_path)

X = data.drop(columns=["label"]).values
y = data["label"].values

print(f"Loaded {len(X)} samples across {len(set(y))} labels: {sorted(set(y))}")

# Split before scaling so test data does not affect the fitted scaler.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print(f"Training on {len(X_train)} samples, testing on {len(X_test)} samples")

# --- Train the classifier ---
model = KNeighborsClassifier(n_neighbors=3)
model.fit(X_train_scaled, y_train)

# --- Test accuracy ---
predictions = model.predict(X_test_scaled)
accuracy = accuracy_score(y_test, predictions)

print(f"\nAccuracy: {accuracy * 100:.1f}%")
print("\nDetailed report:")
print(classification_report(y_test, predictions))

# --- Save the trained model + scaler for later use in the live demo ---
model_dir = os.path.join(script_dir, "model")
os.makedirs(model_dir, exist_ok=True)

with open(os.path.join(model_dir, "classifier.pkl"), "wb") as f:
    pickle.dump(model, f)

with open(os.path.join(model_dir, "scaler.pkl"), "wb") as f:
    pickle.dump(scaler, f)

print(f"\nModel saved to {model_dir}/")
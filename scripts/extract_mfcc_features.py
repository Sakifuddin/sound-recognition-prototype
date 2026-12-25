import librosa
import numpy as np
import os
import csv

N_MFCC = 20  # single source of truth for all scripts

script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
recordings_dir = os.path.join(script_dir, "recordings")
features_dir = os.path.join(script_dir, "features")
os.makedirs(features_dir, exist_ok=True)
output_file = os.path.join(features_dir, "dataset.csv")

def extract_mfcc(file_path, n_mfcc=N_MFCC):
    audio, sample_rate = librosa.load(file_path, sr=None)
    audio, _ = librosa.effects.trim(audio, top_db=20)
    mfccs = librosa.feature.mfcc(y=audio, sr=sample_rate, n_mfcc=n_mfcc)
    return np.mean(mfccs, axis=1)

rows = []
labels_found = sorted(os.listdir(recordings_dir))

for label in labels_found:
    label_folder = os.path.join(recordings_dir, label)
    if not os.path.isdir(label_folder):
        continue
    files = [f for f in os.listdir(label_folder) if f.endswith(".wav")]
    print(f"Processing '{label}': {len(files)} files")
    for file_name in files:
        file_path = os.path.join(label_folder, file_name)
        features = extract_mfcc(file_path)
        rows.append([label] + features.tolist())

header = ["label"] + [f"mfcc_{i+1}" for i in range(N_MFCC)]

with open(output_file, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)

print(f"\nSaved {len(rows)} samples ({N_MFCC} features each) to {output_file}")
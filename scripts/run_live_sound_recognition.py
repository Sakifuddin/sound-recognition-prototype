import sounddevice as sd
import numpy as np
import librosa
import pickle
import os
import json
from vosk import Model, KaldiRecognizer

N_MFCC = 20

script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_dir = os.path.join(script_dir, "model")
vosk_model_path = os.path.join(script_dir, "vosk-model")

# --- Load your custom classifier (for non-verbal sounds) ---
with open(os.path.join(model_dir, "classifier.pkl"), "rb") as f:
    custom_model = pickle.load(f)
with open(os.path.join(model_dir, "scaler.pkl"), "rb") as f:
    scaler = pickle.load(f)

# --- Load Vosk (for actual spoken words) ---
vosk_model = Model(vosk_model_path)

sample_rate = 44100
duration = 1.5

non_verbal_labels = ["clap", "snap", "whistle", "hum"]
word_labels = ["yes", "no", "hello", "stop", "go", "up", "down", "left", "right"]

def extract_mfcc_from_array(audio, sr, n_mfcc=N_MFCC):
    audio_trimmed, _ = librosa.effects.trim(audio, top_db=20)
    if len(audio_trimmed) == 0:
        audio_trimmed = audio
    mfccs = librosa.feature.mfcc(y=audio_trimmed, sr=sr, n_mfcc=n_mfcc)
    return np.mean(mfccs, axis=1)

print("Hybrid live prediction ready! Press Ctrl+C to stop.\n")

while True:
    input("Press Enter, then make a sound...")
    recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1)
    sd.wait()
    audio = recording.flatten()

    # --- Try Vosk speech recognition first ---
    audio_int16 = (audio * 32767).astype(np.int16)
    recognizer = KaldiRecognizer(vosk_model, sample_rate)
    recognizer.AcceptWaveform(audio_int16.tobytes())
    result = json.loads(recognizer.FinalResult())
    spoken_text = result.get("text", "").strip().lower()

    matched_word = None
    for word in word_labels:
        if word in spoken_text:
            matched_word = word
            break

    if matched_word:
        print(f"Prediction (speech engine): {matched_word.upper()}  (heard: \"{spoken_text}\")\n")
    else:
        # --- Fall back to your custom classifier for non-verbal sounds ---
        features = extract_mfcc_from_array(audio, sample_rate)
        features_scaled = scaler.transform([features])
        prediction = custom_model.predict(features_scaled)[0]
        top_probability = max(custom_model.predict_proba(features_scaled)[0]) * 100
        print(
            f"Prediction (custom classifier): {prediction.upper()}  "
            f"(Top class probability: {top_probability:.1f}%; not calibrated)\n"
        )
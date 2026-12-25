import sounddevice as sd
import numpy as np
import librosa
import librosa.display
import matplotlib.pyplot as plt
from scipy import signal as scipy_signal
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

word_labels = ["yes", "no", "hello", "stop", "go", "up", "down", "left", "right"]

def extract_mfcc_from_array(audio, sr, n_mfcc=N_MFCC):
    audio_trimmed, _ = librosa.effects.trim(audio, top_db=20)
    if len(audio_trimmed) == 0:
        audio_trimmed = audio
    mfccs = librosa.feature.mfcc(y=audio_trimmed, sr=sr, n_mfcc=n_mfcc)
    return np.mean(mfccs, axis=1), audio_trimmed

print("Hybrid live dashboard ready! Press Ctrl+C to stop.\n")

while True:
    input("Press Enter, then make a sound...")
    recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1)
    sd.wait()
    audio = recording.flatten()

    features, audio_trimmed = extract_mfcc_from_array(audio, sample_rate)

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
        prediction = matched_word
        score_text = "Speech match (no confidence score)"
        source = "speech engine"
    else:
        features_scaled = scaler.transform([features])
        prediction = custom_model.predict(features_scaled)[0]
        top_probability = max(custom_model.predict_proba(features_scaled)[0]) * 100
        score_text = f"Top class probability: {top_probability:.1f}% (not calibrated)"
        source = "custom classifier"

    # --- Build the 4-panel dashboard ---
    fig, axes = plt.subplots(1, 4, figsize=(20, 4))

    librosa.display.waveshow(audio, sr=sample_rate, ax=axes[0])
    axes[0].set_title("Waveform")
    axes[0].set_xlabel("Time (s)")
    axes[0].set_ylabel("Amplitude")

    freqs, power = scipy_signal.welch(audio_trimmed, fs=sample_rate, nperseg=1024)
    power_db = 10 * np.log10(power + 1e-12)
    axes[1].plot(freqs, power_db)
    axes[1].set_xlim(0, 8000)
    axes[1].set_title("Frequency Spectrum")
    axes[1].set_xlabel("Frequency (Hz)")
    axes[1].set_ylabel("Power (dB)")

    stft_result = librosa.stft(audio_trimmed)
    spec_db = librosa.amplitude_to_db(np.abs(stft_result), ref=np.max)
    librosa.display.specshow(spec_db, sr=sample_rate, x_axis="time", y_axis="hz",
                               cmap="magma", ax=axes[2])
    axes[2].set_title("Spectrogram")

    axes[3].axis("off")
    axes[3].text(0.5, 0.65, prediction.upper(), fontsize=26, ha="center",
                 color="green", weight="bold")
    axes[3].text(0.5, 0.4, score_text, fontsize=11, ha="center", wrap=True)
    axes[3].text(0.5, 0.2, f"({source})", fontsize=10, ha="center", color="gray")
    axes[3].set_title("Prediction")

    plt.tight_layout()
    dashboard_path = os.path.join(script_dir, "plots", "dashboard.png")
    plt.savefig(dashboard_path)
    plt.close(fig)

    print(f"Prediction: {prediction.upper()} ({score_text}, via {source}) — plots/dashboard.png updated\n")
import librosa
import librosa.display
import matplotlib.pyplot as plt
import os

script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
recordings_dir = os.path.join(script_dir, "recordings")

# --- Updated: organized subfolder, matching the spectrum/spectrogram scripts ---
plots_dir = os.path.join(script_dir, "plots")
waveform_dir = os.path.join(plots_dir, "waveforms")
os.makedirs(waveform_dir, exist_ok=True)

label = "clap"
sample_file = os.path.join(recordings_dir, label, f"{label}_1.wav")

signal, sample_rate = librosa.load(sample_file, sr=None)

print(f"Loaded: {sample_file}")
print(f"Sample rate: {sample_rate} Hz")
print(f"Number of samples: {len(signal)}")
print(f"Duration: {len(signal) / sample_rate:.2f} seconds")

plt.figure(figsize=(10, 4))
librosa.display.waveshow(signal, sr=sample_rate)
plt.title(f"Waveform: {label}")
plt.xlabel("Time (s)")
plt.ylabel("Amplitude")
plt.tight_layout()

save_path = os.path.join(waveform_dir, f"{label}_waveform.png")
plt.savefig(save_path)
print(f"Saved plot as {save_path}")
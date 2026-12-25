import librosa
import librosa.display
import numpy as np
import matplotlib.pyplot as plt
import os

script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
recordings_dir = os.path.join(script_dir, "recordings")

plots_dir = os.path.join(script_dir, "plots")
spectrogram_dir = os.path.join(plots_dir, "spectrograms")
os.makedirs(spectrogram_dir, exist_ok=True)

label = "yes"
sample_file = os.path.join(recordings_dir, label, f"{label}_1.wav")

audio, sample_rate = librosa.load(sample_file, sr=None)
audio, _ = librosa.effects.trim(audio, top_db=20)

# --- STFT: runs FFT repeatedly across sliding time windows ---
stft_result = librosa.stft(audio)
spectrogram_db = librosa.amplitude_to_db(np.abs(stft_result), ref=np.max)

plt.figure(figsize=(10, 5))
librosa.display.specshow(spectrogram_db, sr=sample_rate, x_axis="time", y_axis="hz", cmap="magma")
plt.colorbar(format="%+2.0f dB")
plt.title(f"Spectrogram: {label}")
plt.tight_layout()

save_path = os.path.join(spectrogram_dir, f"{label}_spectrogram.png")
plt.savefig(save_path)
print(f"Saved plot as {save_path}")
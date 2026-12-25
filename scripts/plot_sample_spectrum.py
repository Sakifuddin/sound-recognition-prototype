import librosa
import numpy as np
from scipy import signal as scipy_signal
import matplotlib.pyplot as plt
import os

script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
recordings_dir = os.path.join(script_dir, "recordings")

# --- NEW: organized subfolders inside plots/ ---
plots_dir = os.path.join(script_dir, "plots")
waveform_dir = os.path.join(plots_dir, "waveforms")
spectrum_dir = os.path.join(plots_dir, "spectrums")
os.makedirs(waveform_dir, exist_ok=True)
os.makedirs(spectrum_dir, exist_ok=True)

label = "yes"  # Change this to the desired label (e.g., "go", "left", "right", etc.)

sample_file = os.path.join(recordings_dir, label, f"{label}_1.wav")

audio, sample_rate = librosa.load(sample_file, sr=None)
audio, _ = librosa.effects.trim(audio, top_db=20)

# --- Welch's method: a smoothed, averaged spectrum instead of one raw jittery FFT ---
frequencies, power = scipy_signal.welch(audio, fs=sample_rate, nperseg=1024)
power_db = 10 * np.log10(power + 1e-12)  # log scale, avoiding log(0)

plt.figure(figsize=(10, 4))
plt.plot(frequencies, power_db, linewidth=1.5)
plt.title(f"Frequency Spectrum: {label}")
plt.xlabel("Frequency (Hz)")
plt.ylabel("Power (dB)")
plt.xlim(0, 8000)
plt.tight_layout()

save_path = os.path.join(spectrum_dir, f"{label}_spectrum.png")
plt.savefig(save_path)
print(f"Saved plot as {save_path}")
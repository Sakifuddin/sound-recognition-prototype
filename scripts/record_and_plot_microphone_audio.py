import sounddevice as sd
import numpy as np
import matplotlib.pyplot as plt
import os

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
output_dir = os.path.join(project_root, "plots", "waveforms")
os.makedirs(output_dir, exist_ok=True)
duration = 3
sample_rate = 44100

print("Recording... Sound LOUDLY during this!")
recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1)
sd.wait()

print("Min value:", recording.min())
print("Max value:", recording.max())
print("Mean value:", recording.mean())

plt.plot(recording)
plt.title("Your recorded waveform")
plt.xlabel("Sample number (time)")
plt.ylabel("Amplitude")
plt.tight_layout()
save_path = os.path.join(output_dir, "microphone_test_waveform.png")
plt.savefig(save_path)
plt.show()
print(f"Saved plot as {save_path}")

# This will make waveform for your sound
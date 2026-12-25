
import sounddevice as sd
from scipy.io.wavfile import write
import numpy as np
import os
import difflib

script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
recordings_dir = os.path.join(script_dir, "recordings")

valid_labels = ["clap", "snap", "whistle", "hum", "yes", "no", "hello",
                 "stop", "go", "up", "down", "left", "right"]

sample_rate = 44100
duration = 1.5

raw_input_label = input(f"Which sound are you recording? {valid_labels}: ")
cleaned = raw_input_label.strip().lower()

if cleaned in valid_labels:
    label = cleaned
else:
    closest = difflib.get_close_matches(cleaned, valid_labels, n=1, cutoff=0.6)
    if closest:
        label = closest[0]
        print(f"Interpreted '{raw_input_label}' as '{label}'")
    else:
        print(f"'{raw_input_label}' doesn't match any known label.")
        exit()

count = int(input("How many NEW samples do you want to record for this sound? "))

folder = os.path.join(recordings_dir, label)
os.makedirs(folder, exist_ok=True)

# Find the highest existing number so gaps in numbering cannot cause overwrites.
existing_numbers = []
for existing_file in os.listdir(folder):
    prefix = f"{label}_"
    if existing_file.startswith(prefix) and existing_file.endswith(".wav"):
        number = existing_file[len(prefix):-4]
        if number.isdigit():
            existing_numbers.append(int(number))
start_index = max(existing_numbers, default=0) + 1

for i in range(count):
    file_number = start_index + i
    input(f"Press Enter, then make the '{label}' sound (recording #{file_number})...")
    print("Recording...")
    recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1)
    sd.wait()

    filename = os.path.join(folder, f"{label}_{file_number}.wav")
    write(filename, sample_rate, recording)
    print(f"Saved: {filename}")

print("Done recording this batch!")
import sounddevice as sd
import numpy as np

duration = 3  # seconds
sample_rate = 44100

print("Recording... make a sound!")
recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1)
sd.wait()  # wait until recording finishes
print("Done recording!")

print("Shape of recorded data:", recording.shape)
print("First 10 sample values:", recording[:10].flatten())

# This will convert your sound into coded digital variables as an input for your program. You can use this data to analyze the sound, visualize it.
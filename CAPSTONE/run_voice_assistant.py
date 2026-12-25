import sounddevice as sd
import numpy as np
import json
import os
from vosk import Model, KaldiRecognizer
from assistant_responses import get_response
import pyttsx3

script_dir = os.path.dirname(os.path.abspath(__file__))       # .../Math-fair-sound-project/CAPSTONE
project_root = os.path.dirname(script_dir)                     # .../Math-fair-sound-project
vosk_model_path = os.path.join(project_root, "vosk-model")     # .../Math-fair-sound-project/vosk-model

vosk_model = Model(vosk_model_path)

sample_rate = 44100
duration = 4  # a bit longer than your sound-recognition clips, since sentences take more time to say

engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)

def speak(text):
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()

def listen_and_transcribe():
    print("Listening... speak your question now.")
    recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1)
    sd.wait()
    audio = recording.flatten()

    audio_int16 = (audio * 32767).astype(np.int16)
    recognizer = KaldiRecognizer(vosk_model, sample_rate)
    recognizer.AcceptWaveform(audio_int16.tobytes())
    result = json.loads(recognizer.FinalResult())
    return result.get("text", "").strip()

if __name__ == "__main__":
    speak("Voice assistant ready. Press Enter, then ask your question.")

    while True:
        input("\nPress Enter to ask a question (or Ctrl+C to quit)...")
        heard_text = listen_and_transcribe()

        if not heard_text:
            speak("I didn't catch that, could you try again?")
            continue

        print(f"You said: {heard_text}")
        response = get_response(heard_text)
        speak(response)
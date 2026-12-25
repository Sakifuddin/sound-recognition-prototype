import sounddevice as sd
import numpy as np
import json
import os
from vosk import Model, KaldiRecognizer
from assistant_responses import get_response
import pyttsx3

script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
vosk_model_path = os.path.join(project_root, "vosk-model")

vosk_model = Model(vosk_model_path)

sample_rate = 44100
duration = 4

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

def handle_question(user_text):
    print(f"You asked: {user_text}")
    response = get_response(user_text)
    speak(response)

if __name__ == "__main__":
    speak("Assistant ready. Type V to speak, or T to type your question. Type quit to exit.")

    while True:
        mode = input("\n[V]oice or [T]ype? (or 'quit'): ").strip().lower()

        if mode == "quit":
            speak("Goodbye! Thanks for checking out the project.")
            break

        elif mode == "v":
            heard_text = listen_and_transcribe()
            if not heard_text:
                speak("I didn't catch that, could you try again?")
                continue
            handle_question(heard_text)

        elif mode == "t":
            typed_text = input("Type your question: ").strip()
            if not typed_text:
                continue
            handle_question(typed_text)

        else:
            print("Please type V, T, or quit.")
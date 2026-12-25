import sys
import re
from datetime import datetime

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

knowledge_base = {
    # --- Project / math concepts ---
    "fft": "The Fast Fourier Transform, or F F T, breaks a sound wave into the individual frequencies that make it up. It's like unmixing paint colors back into the original colors.",
    "sampling": "Sampling means measuring the sound wave's strength thousands of times per second, turning a continuous wave into a list of numbers a computer can understand.",
    "nyquist": "The Nyquist theorem says you need to sample at least twice as fast as the highest frequency you want to capture. That's why audio is usually sampled at 44100 times per second.",
    "spectrogram": "A spectrogram is a picture that shows time on one side, frequency on the other, and color showing how strong each frequency is. It's like a fingerprint of a sound.",
    "spectrum": "A frequency spectrum shows which pitches are present in a sound and how strong each one is, without showing when they happened.",
    "waveform": "A waveform shows how loud a sound is at every instant in time, before any frequency math is applied.",
    "mfcc": "M F C C stands for Mel Frequency Cepstral Coefficients. It's a way of compressing a sound down into just a handful of numbers that describe its unique character.",
    "knn": "I use a method called K Nearest Neighbors. When I hear a new sound, I compare it to sounds I already know, and go with whichever group it matches closest.",
    "vosk": "Vosk is an offline speech recognition engine. It's what lets me understand actual spoken words without needing the internet.",
    "how do you work": "I listen through a microphone, turn the sound into numbers using sampling, break it into frequencies using a Fourier Transform, and then compare it against sounds I've already learned.",
    "who are you": "I'm a small locally running voice assistant, built using the exact same math and code from this math fair project.",
    "what is this project": "This project explores how mathematics allows computers to understand sound, using Fourier Transforms, spectrograms, and pattern recognition.",
    "accuracy": "The measured accuracy depends on the dataset and evaluation split; this small project has not been independently benchmarked.",
    "python": "This whole project is built in Python, using libraries like librosa, numpy, and scikit-learn.",
    "how this project works": "I record sound, turn it into numbers, analyze the frequencies, and then compare it to sounds I've learned. I can also understand spoken questions and answer them using my knowledge base or by looking things up online.",

    # --- Identity / personality ---
    "your name": "You can just call me the Math Fair Assistant.",
    "are you human": "Nope, I'm just Python code and some math running on this laptop.",
    "are you real ai": "I'm a simple version, running fully offline on this laptop, without needing the internet.",
    "what can you do": "I can answer questions about this project, recognize sounds like claps and whistles, tell you the time, and chat a little too. If I don't know something, I can even try looking it up online.",
    "how old are you": "I was just built for this project, so I'm quite new.",
    "do you sleep": "Nope, I'm always ready whenever the microphone picks something up.",
    "how are you": "I'm running smoothly, thanks for asking! How are you?",
    "what are you": "I'm a locally running voice assistant, built using signal processing and machine learning.",
    "made you": "I was built by Sakif for this math fair project.",
    "who made you": "I was built by Sakif for this math fair project.",

    # --- Fun / small talk ---
    "tell me a joke": "Why did the sound wave break up with the microphone? It just wasn't picking up what it was putting down.",
    "sing": "I'd love to, but my voice synthesizer isn't quite ready for a music career yet.",
    "favorite": "If I had to pick, I'd say the Fourier Transform — it's the heart of this whole project.",
    "i love you": "That's sweet! I appreciate it, even though I'm just running on math and code.",
    "good job": "Thank you! A lot of math went into making that possible.",
    "what's your favorite sound": "I really like the sound of a whistle — it's simple, clear, and easy to recognize.",
    "what's your favorite color": "I don't see colors, but if I could, I'd probably like the color of a spectrogram — it's full of interesting patterns.",
    "what's your favorite number": "I like the number 44100, since that's how many times per second I sample sound.",


    # --- Greetings / closings ---
    "hello": "Hi there! Ask me about FFT, sampling, spectrograms, or this project in general.",
    "hi": "Hello! Feel free to ask me anything about this project.",
    "hey": "Hey! What would you like to know?",
    "thank you": "You're very welcome! Feel free to ask me anything else about this project.",
    "thanks": "You're welcome!",
    "bye": "Goodbye! Thanks for checking out the project.",
    "goodbye": "See you later!",
    "nice to meet you": "Nice to meet you too!",

    # --- Help ---
    "help": "You can ask me about FFT, sampling, spectrograms, MFCC, accuracy, or just say hello. I can also tell you the time, date, or weather, and I can look things up online too.",
    "what should i ask": "Try asking me 'what is FFT' or 'how do you work' — those are great starting points.",
}

fallback_response = "I'm not sure about that one, and I couldn't find anything online either. Try asking about FFT, sampling, spectrograms, or how this project works."

def get_time_response():
    now = datetime.now().strftime("%I:%M %p")
    return f"Right now it's {now}."

def get_date_response():
    today = datetime.now().strftime("%A, %B %d")
    return f"Today is {today}."

def get_weather_response(city="Dhaka"):
    if not HAS_REQUESTS:
        return "I can't check the weather right now — the requests library isn't installed."
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}"
        geo = requests.get(geo_url, timeout=3).json()
        lat = geo["results"][0]["latitude"]
        lon = geo["results"][0]["longitude"]
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        weather = requests.get(weather_url, timeout=3).json()
        temp = weather["current_weather"]["temperature"]
        return f"It's currently about {temp} degrees Celsius in {city}."
    except Exception:
        return "I can't reach the internet right now to check the weather."

def search_duckduckgo(query):
    """Try DuckDuckGo's free Instant Answer API first — good for quick facts/definitions."""
    try:
        url = "https://api.duckduckgo.com/"
        params = {"q": query, "format": "json", "no_html": 1, "skip_disambig": 1}
        response = requests.get(url, params=params, timeout=4).json()
        text = response.get("AbstractText", "").strip()
        return text if text else None
    except Exception:
        return None

def search_wikipedia(query):
    """Fallback to Wikipedia's summary API if DuckDuckGo has nothing useful."""
    try:
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{query.replace(' ', '_')}"
        response = requests.get(url, timeout=4).json()
        extract = response.get("extract", "").strip()
        return extract if extract else None
    except Exception:
        return None

def search_internet(query):
    if not HAS_REQUESTS:
        return None
    result = search_duckduckgo(query)
    if result:
        return result
    result = search_wikipedia(query)
    if result:
        return result
    return None

def contains_word(text, phrase):
    """Whole-word/phrase match, so 'no' won't wrongly match inside 'know' or 'snow'."""
    pattern = r"\b" + re.escape(phrase) + r"\b"
    return re.search(pattern, text) is not None

def get_response(user_input):
    text = user_input.lower().strip()

    if contains_word(text, "time"):
        return get_time_response()
    if contains_word(text, "date") or "day is it" in text:
        return get_date_response()
    if contains_word(text, "weather"):
        return get_weather_response()

    for keyword in sorted(knowledge_base.keys(), key=len, reverse=True):
        if contains_word(text, keyword):
            return knowledge_base[keyword]

    # --- Nothing matched locally — try the internet as a last resort ---
    internet_answer = search_internet(user_input)
    if internet_answer:
        # Keep spoken answers from running on forever
        if len(internet_answer) > 400:
            internet_answer = internet_answer[:400].rsplit(".", 1)[0] + "."
        return f"I looked that up online: {internet_answer}"

    return fallback_response

if __name__ == "__main__":
    print("Assistant ready. Type 'quit' to exit.\n")
    sys.stdout.flush()
    while True:
        try:
            text = input("Ask me something: ")
        except EOFError:
            print("\n[No input stream detected — try running this from a real terminal]")
            break

        if text.strip().lower() == "quit":
            break

        response = get_response(text)
        print("Assistant:", response)
        sys.stdout.flush()
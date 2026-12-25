import sounddevice as sd
import numpy as np
import json
import os
import threading
import math
import textwrap
import traceback
import pygame
from vosk import Model, KaldiRecognizer
from assistant_responses import get_response
import pyttsx3

script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
vosk_model_path = os.path.join(project_root, "vosk-model")

vosk_model = Model(vosk_model_path)

sample_rate = 44100
duration = 5  # slightly longer, so longer questions don't get cut off

state = "idle"
busy = False
running = True
typing_mode = False
typed_text = ""
last_response = ""

def speak(text):
    global state, last_response
    state = "speaking"
    last_response = text
    print("Assistant:", text)
    local_engine = pyttsx3.init()
    local_engine.setProperty('rate', 150)
    local_engine.setProperty('volume', 1.0)
    local_engine.say(text)
    local_engine.runAndWait()
    local_engine.stop()
    del local_engine
    state = "idle"

def listen_and_transcribe():
    global state
    state = "listening"
    recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1)
    sd.wait()
    audio = recording.flatten()

    state = "thinking"
    audio_int16 = (audio * 32767).astype(np.int16)
    recognizer = KaldiRecognizer(vosk_model, sample_rate)
    recognizer.AcceptWaveform(audio_int16.tobytes())
    result = json.loads(recognizer.FinalResult())
    return result.get("text", "").strip()

def handle_voice_in_background():
    global busy, state
    busy = True
    try:
        heard = listen_and_transcribe()
        if not heard:
            speak("I didn't catch that, could you try again?")
        else:
            response = get_response(heard)
            speak(response)
    except Exception as e:
        print("ERROR in voice handling:", e)
        traceback.print_exc()
        state = "idle"
    finally:
        busy = False

def handle_text_in_background(text):
    global busy, state
    busy = True
    try:
        response = get_response(text)
        speak(response)
    except Exception as e:
        print("ERROR in text handling:", e)
        traceback.print_exc()
        state = "idle"
    finally:
        busy = False

STATE_COLORS = {
    "idle": (60, 110, 220),
    "listening": (0, 210, 255),
    "thinking": (255, 170, 0),
    "speaking": (0, 230, 140),
}

def run_animation():
    global typing_mode, typed_text, running
    pygame.init()
    screen = pygame.display.set_mode((700, 650))
    pygame.display.set_caption("Assistant Visual")
    clock = pygame.time.Clock()

    # --- Use Pygame's built-in default font (None) instead of "arial" — always works, never hangs ---
    font_big = pygame.font.SysFont(None, 32)
    font_small = pygame.font.SysFont(None, 22)
    font_state = pygame.font.SysFont(None, 30, bold=True)

    glow_surface = pygame.Surface((400, 400), pygame.SRCALPHA).convert_alpha()

    t = 0
    center = (350, 230)
    last_color = None

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if typing_mode:
                    if event.key == pygame.K_RETURN:
                        if typed_text.strip() and not busy:
                            question = typed_text.strip()
                            typed_text = ""
                            typing_mode = False
                            threading.Thread(target=handle_text_in_background, args=(question,), daemon=True).start()
                    elif event.key == pygame.K_BACKSPACE:
                        typed_text = typed_text[:-1]
                    elif event.key == pygame.K_ESCAPE:
                        typing_mode = False
                        typed_text = ""
                    else:
                        if event.unicode.isprintable():
                            typed_text += event.unicode
                else:
                    if event.key == pygame.K_v and not busy:
                        threading.Thread(target=handle_voice_in_background, daemon=True).start()
                    elif event.key == pygame.K_t and not busy:
                        typing_mode = True
                        typed_text = ""
                    elif event.key == pygame.K_ESCAPE:
                        running = False

        screen.fill((12, 12, 22))
        color = STATE_COLORS.get(state, (100, 100, 100))

        if state == "idle":
            radius = 60 + 5 * math.sin(t * 2)
        elif state == "listening":
            radius = 75 + 15 * math.sin(t * 8)
        elif state == "thinking":
            radius = 68 + 8 * math.sin(t * 14)
        else:
            radius = 80 + 20 * abs(math.sin(t * 10))

        if color != last_color:
            glow_surface.fill((0, 0, 0, 0))
            for i in range(4, 0, -1):
                alpha = int(20 * (5 - i))
                radius_layer = int(50 + i * 12)
                pygame.draw.circle(glow_surface, (*color, alpha), (200, 200), radius_layer)
            last_color = color

        screen.blit(glow_surface, (center[0] - 200, center[1] - 200))
        pygame.draw.circle(screen, color, center, int(radius))

        if state != "speaking":
            particle_count = 8
            orbit_radius = radius + 30
            for i in range(particle_count):
                angle = t * 2 + (i * (2 * math.pi / particle_count))
                px = center[0] + orbit_radius * math.cos(angle)
                py = center[1] + orbit_radius * math.sin(angle)
                pygame.draw.circle(screen, color, (int(px), int(py)), 4)

        debug_surface = font_small.render(f"busy={busy}", True, (90, 90, 100))
        screen.blit(debug_surface, (10, 10))

        label = font_state.render(state.upper(), True, (255, 255, 255))
        screen.blit(label, (350 - label.get_width() // 2, 360))

        # --- FULL response text, wrapped across multiple lines, no truncation ---
        if last_response and state != "listening":
            wrapped_lines = textwrap.wrap(last_response, width=60)
            start_y = 400
            for i, line in enumerate(wrapped_lines):
                line_surface = font_small.render(line, True, (190, 190, 210))
                screen.blit(line_surface, (350 - line_surface.get_width() // 2, start_y + i * 24))

        if typing_mode:
            box_rect = pygame.Rect(50, 560, 600, 50)
            pygame.draw.rect(screen, (30, 30, 50), box_rect, border_radius=8)
            pygame.draw.rect(screen, (0, 210, 255), box_rect, width=2, border_radius=8)
            text_surface = font_big.render(typed_text + "|", True, (255, 255, 255))
            screen.blit(text_surface, (60, 572))
            hint = font_small.render("Press Enter to send, Esc to cancel", True, (150, 150, 170))
            screen.blit(hint, (350 - hint.get_width() // 2, 615))
        else:
            hint = font_small.render("Press V to speak  |  Press T to type  |  Esc to quit", True, (150, 150, 170))
            screen.blit(hint, (350 - hint.get_width() // 2, 615))

        pygame.display.flip()
        t += clock.tick(24) / 1000

    pygame.quit()

if __name__ == "__main__":
    run_animation()
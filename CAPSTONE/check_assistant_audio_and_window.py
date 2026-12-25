import pyttsx3
import pygame

# --- Test 1: Text-to-speech ---
engine = pyttsx3.init()
engine.say("Hello, I am your local voice assistant test.")
engine.runAndWait()
print("pyttsx3 test complete — did you hear it speak?")

# --- Test 2: pygame window ---
pygame.init()
screen = pygame.display.set_mode((400, 400))
pygame.display.set_caption("Pygame Test")

running = True
while running:
    screen.fill((20, 20, 40))
    pygame.draw.circle(screen, (0, 200, 255), (200, 200), 80)
    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

pygame.quit()
print("pygame test complete — did a window with a blue circle appear?")

import pyttsx3

engine = pyttsx3.init()
engine.setProperty('rate', 150)   # default is often ~200, which can sound rushed/choppy
engine.setProperty('volume', 1.0)

engine.say("Hello, I am your local voice assistant test.")
engine.runAndWait()
engine.stop()
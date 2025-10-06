import ollama
import speech_recognition as sr
import pyttsx3
import pygame
import threading
import time

# --- Setup for PNGtuber Visuals ---
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snailtuber")

# screen_text = pygame.font.SysFont()
# pygame.Surface

# Load your PNG images
try:
    snail_closed_img = pygame.image.load("images/SM_closedMouthImage.png").convert_alpha()
    snail_open_img = pygame.image.load("images/SM_openMouthImage.png").convert_alpha()
except pygame.error as e:
    print(f"Error loading images: {e}")
    print("Please make sure 'snail_closed.png' and 'snail_open.png' are in the same directory.")
    exit()

# Scale images to a reasonable size
snail_closed_img = pygame.transform.scale(snail_closed_img, (300, 300))
snail_open_img = pygame.transform.scale(snail_open_img, (300, 300))

# Get the snail's position
snail_rect = snail_closed_img.get_rect(center=(WIDTH // 2, HEIGHT // 2))

is_speaking = False
def on_start(name, words):
    global is_speaking
    is_speaking = True
def on_end(name, completed):
    global is_speaking
    is_speaking = False

# --- Core Chat and TTS Setup ---
r = sr.Recognizer()
engine = pyttsx3.init()
engine.connect('started-utterance', on_start)
engine.connect('finished-utterance', on_end)

# Set up the Ollama model
model = 'llama3:8b'

print("Initializing the Snailtuber...")
# Use the microphone as the audio source
with sr.Microphone() as source:
    print("Snailtuber is ready. You can speak now.")

    running = True
    while running:
        # Event handling for closing the window
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # --- Visuals Loop ---
        screen.fill((255, 255, 255))  # White background
        if is_speaking:
            screen.blit(snail_open_img, snail_rect)
        else:
            screen.blit(snail_closed_img, snail_rect)
        pygame.display.flip()

        # --- Audio Processing (in a separate thread to avoid freezing the UI) ---
        def process_audio(running):
            try:
                # Adjust for ambient noise and listen for user input
                r.adjust_for_ambient_noise(source, duration=0.5)
                audio = r.listen(source)

                # Convert speech to text
                user_input = r.recognize_google(audio)
                print(f"You said: {user_input}")

                if user_input.lower() in ["exit", "bye", "goodbye"]:
                    print("Snailtuber: Goodbye!")
                    engine.say("Goodbye!")
                    engine.runAndWait()
                    running = False
                    return

                # Get response from Ollama
                response = ollama.generate(model=model, prompt=user_input)
                snail_response = response['response']

                print(f"Snailtuber: {snail_response}")

                # Speak the response aloud
                engine.say(snail_response)
                engine.runAndWait()

            except sr.UnknownValueError:
                print("Snailtuber: Sorry, I could not understand the audio.")
                engine.say("Sorry, I could not understand the audio.")
                engine.runAndWait()
            except sr.RequestError as e:
                print(f"Snailtuber: Could not request results; {e}")

        # Start a new thread to handle the audio so the main loop can keep the window responsive
        # The first time through the loop, we will block until audio is received
        # if not is_speaking:
        #     audio_thread = threading.Thread(target=process_audio)
        #     audio_thread = threading.Thread(target=process_audio, args=(running,))
        #     audio_thread.join()  # Wait for the thread to finish processing the response

    # Clean up Pygame
    pygame.quit()
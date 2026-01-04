# import ollama
# import speech_recognition as sr
# import pyttsx3
# import threading
# import json
# from vosk import Model
# import queue  

# import pygame
# import win32api
# import win32con
# import win32gui
# import time

# pygame.init()
# WIDTH, HEIGHT = 800, 600
# screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.NOFRAME)
# pygame.display.set_caption("Snailtuber")

# try:
#     snail_closed_img = pygame.image.load("images/SM_closedMouthImage.png").convert_alpha()
#     snail_open_img = pygame.image.load("images/SM_openMouthImage.png").convert_alpha()
# except pygame.error as e:
#     print(f"Error loading images: {e}")
#     exit()

# snail_closed_img = pygame.transform.scale(snail_closed_img, (300, 300))
# snail_open_img = pygame.transform.scale(snail_open_img, (300, 300))
# snail_rect = snail_closed_img.get_rect(center=(WIDTH // 2, HEIGHT // 2))

# TRANSPARENT_COLOR = (0, 255, 0)
# hwnd = pygame.display.get_wm_info()["window"]
# styles = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
# styles |= win32con.WS_EX_LAYERED
# win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, styles)
# win32gui.SetLayeredWindowAttributes(hwnd, win32api.RGB(*TRANSPARENT_COLOR), 0, win32con.LWA_COLORKEY)

# # global vars for LLM output queue and speaking 
# is_speaking = False
# audio_thread_running = True
# response_queue = queue.Queue()  

# # chat and speech
# r = sr.Recognizer()
# model = 'llama3:8b'
# VOSK_MODEL_PATH = "vosk-model"
# mic = sr.Microphone()

# print("Initializing the Snailtuber with local Vosk model...")

# # thread for convo
# def process_audio():
#     global audio_thread_running

#     # listen and get text
#     try:
#         vosk_model_object = Model(VOSK_MODEL_PATH)
#         r.vosk_model = vosk_model_object
#     except Exception as e:
#         print(f"Error loading Vosk model from {VOSK_MODEL_PATH}.")
#         print(e)
#         audio_thread_running = False
#         return

#     with mic as source:
#         r.adjust_for_ambient_noise(source, duration=0.5)
#         print("Snailtuber is ready. You can speak now.")
        
#         while audio_thread_running:
#             try:
#                 print("Listening...")
#                 audio = r.listen(source)
#                 vosk_result_str = r.recognize_vosk(audio)
#                 vosk_result_json = json.loads(vosk_result_str)
#                 user_input = vosk_result_json.get("text", "").strip()

#                 # if is_speaking:
#                 #     time.sleep(0.5)
#                 #     continue

#                 # print("Listening...")
#                 # audio = r.listen(source)

#                 # if not user_input:
#                 #     continue
                
#                 print(f"You said: {user_input}")

#                 if user_input.lower() in ["exit", "bye", "goodbye"]:
#                     print("Snailtuber: Goodbye!")
#                     response_queue.put("Goodbye!")
#                     break

#                 response = ollama.generate(model=model, prompt=user_input)
#                 snail_response = response['response']
#                 print(f"Snailtuber: {snail_response}")

#                 # pass to main thread
#                 response_queue.put(snail_response)

#             except sr.UnknownValueError:
#                 print("Vosk could not understand the audio.")
#             except sr.RequestError as e:
#                 print(f"Recognizer error; {e}")
        
#     print("Audio thread finished.")

# def process_speech():
#     global is_speaking
    
#     # Initialize pyttsx3 inside the thread for safety
#     try:
#         # NOTE: Ditching SAPI5 to avoid thread-related conflicts, 
#         # but you can try to keep it if it works better on your system.
#         local_engine = pyttsx3.init()
#         rate = local_engine.getProperty('rate')
#         local_engine.setProperty('rate', rate + 50) # Speed up TTS
#     except Exception as e:
#         print(f"Error initializing pyttsx3 in speaker thread: {e}")
#         return

#     while audio_thread_running:
#         try:
#             # Blocks until an item is available. This is intentional.
#             text_to_say = response_queue.get(timeout=0.1) 
            
#             # --- SPEAKING LOGIC ---
#             is_speaking = True
#             # print(f"[SPEAKER] Speaking: {text_to_say[:30]}...")
            
#             local_engine.say(text_to_say)
#             local_engine.runAndWait() # The thread blocks HERE, not the main loop!
            
#             is_speaking = False
            
#             if text_to_say == "Goodbye!":
#                 global running
#                 running = False
            
#             response_queue.task_done() # Signal that the item is processed

#         except queue.Empty:
#             # Continue the loop if no item is available after timeout
#             continue
#         except Exception as e:
#             print(f"Speaker thread error: {e}")
#             break

# audio_thread = threading.Thread(target=process_audio, daemon=True)
# audio_thread.start()

# speaker_thread = threading.Thread(target=process_speech, daemon=True)
# speaker_thread.start()

# # main thread
# # try:
# #     engine = pyttsx3.init(driverName='sapi5')
# # except Exception:
# #     engine = pyttsx3.init()

# running = True
# while running:
#     for event in pygame.event.get():
#         if event.type == pygame.QUIT:
#             running = False

#     # Check queue, handle speaking in main thread
#     # try:
#     #     text_to_say = response_queue.get_nowait() # Use get_nowait to avoid blocking
        
#     #     is_speaking = True
#     #     engine.say(text_to_say)
#     #     engine.runAndWait()
#     #     is_speaking = False

#     #     if text_to_say == "Goodbye!":
#     #         running = False

#     # except queue.Empty:
#     #     pass

#     # draw snail
#     screen.fill(TRANSPARENT_COLOR)
#     if is_speaking:
#         screen.blit(snail_open_img, snail_rect)
#     else:
#         screen.blit(snail_closed_img, snail_rect)
#     pygame.display.flip()

# audio_thread_running = False
# audio_thread.join(1) 
# speaker_thread.join(1)
# pygame.quit()
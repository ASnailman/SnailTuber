import ollama
import speech_recognition as sr
import threading
from faster_whisper import WhisperModel
import queue, time
import re
import pygame
import win32api
import win32con
import win32gui
from RealtimeTTS import TextToAudioStream, SystemEngine

MODEL_SIZE = "base.en"  
MODEL_NAME = 'llama3.2:3b'
TRANSPARENT_COLOR = (0, 255, 0)

# realtimetts
engine = SystemEngine() 
stream = TextToAudioStream(engine)

task_queue = queue.Queue()
is_speaking = False
is_thinking = False 
stop_requested = False
running = True

def speech_thread(text):
    global is_speaking, is_thinking, stop_requested
    print(f"[SNAILTUBER]: {text}")

    stop_requested = False 
    is_speaking = True
    
    try:
        # # Feed the AI response to the stream
        # stream.feed(text)
        
        # # play_async runs in a background thread so our loop stays active
        # stream.play_async()
        
        # # This loop monitors the stream so the KILL SWITCH actually works
        # while stream.is_playing():
        #     if stop_requested:
        #         stream.stop() # Instant audio kill
        #         break
        #     time.sleep(0.05)

        sentences = text.split(".")
        for sentence in sentences:
            # Feed the AI response to the stream
            stream.feed(sentence)
            
            # play_async runs in a background thread so our loop stays active
            stream.play_async()
            print(list(task_queue.queue))
            # This loop monitors the stream so the KILL SWITCH actually works
            while stream.is_playing():
                
                if stop_requested or ("stop" in list(task_queue.queue)):
                    stream.stop() # Instant audio kill
                    clear_queue(task_queue)
                    break
                time.sleep(0.05)
                
    except Exception as e:
        print(f"TTS Error: {e}")
    finally:
        is_speaking = False
        is_thinking = False
        stop_requested = False

def clear_queue(q):
    while not q.empty():
        try:
            q.get_nowait()
            q.task_done()  # Important if you use q.join() elsewhere
        except queue.Empty:
            break

def ear_worker():
    global running, is_speaking, is_thinking, stop_requested
    model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
    r = sr.Recognizer()
    
    r.pause_threshold = 2.0
    r.energy_threshold = 300
    r.dynamic_energy_threshold = True 
    
    with sr.Microphone() as mic:
        print("Calibrating background noise...")
        r.adjust_for_ambient_noise(mic, duration=2)
        
        # listen for stop
        # if is_speaking:
        #     try:
        #         print("ahoo")
        #         audio = r.listen(mic, phrase_time_limit=1.5, timeout=0.8)
        #         segments, _ = model.transcribe(audio.get_wav_data())
        #         text = "".join([s.text for s in segments]).strip().lower()
                
        #         if "stop" in text:
        #             print("!!! STOP COMMAND DETECTED !!!")
        #             stop_requested = True
        #             task_queue.put("stop")
        #             stream.stop()
        #     except Exception as e:
        #         print(f"Stop Error: {e}")
        
        while running:
            # if is_thinking:
            #     print("baloo")
            #     time.sleep(0.2)
            #     continue

            # if is_speaking:
            #     try:
            #         print("ahoo")
            #         audio = r.listen(mic, phrase_time_limit=1.5, timeout=0.8)
            #         segments, _ = model.transcribe(audio.get_wav_data())
            #         text = "".join([s.text for s in segments]).strip().lower()
                    
            #         if "stop" in text:
            #             print("!!! STOP COMMAND DETECTED !!!")
            #             stop_requested = True
            #             task_queue.put("stop")
            #             stream.stop()
            #     except Exception as e:
            #         print(f"Stop Error: {e}")
                
            try:
                print("Listening...")
                audio = r.listen(mic, phrase_time_limit=None, timeout=None)
                
                if is_speaking or is_thinking: continue

                temp_audio = "temp_audio.wav"
                with open(temp_audio, "wb") as f:
                    f.write(audio.get_wav_data())
                
                segments, _ = model.transcribe(temp_audio, beam_size=5)
                text = "".join([s.text for s in segments]).strip()
                if text and len(text) > 2:
                    print(f"[YOU]: {text}")
                    task_queue.put(text)

                if "stop" in text:
                    print("!!! STOP COMMAND DETECTED !!!")
                    stop_requested = True
                    task_queue.put("stop")
                    print("stop heard")
                    stream.stop()
            except Exception as e:
                print(f"Whisper Error: {e}")

def brain_worker():
    global is_thinking
    while running:
        try:
            question = task_queue.get(timeout=1)
            lowered_question = question.lower()
            
            start_words = ["hey snail", "hey, snail", "ok", "okay", "snailtuber"]
            if any(word in lowered_question for word in start_words) or is_speaking:
                is_thinking = True

                clean_prompt = lowered_question
                for word in start_words:
                    clean_prompt = clean_prompt.replace(word, "")
                clean_prompt = clean_prompt.strip()
                
                if not clean_prompt:
                    clean_prompt = "Say hello and ask me what I want."

                response = ollama.generate(
                    model=MODEL_NAME, 
                    prompt=clean_prompt,
                    system="Keep answers short. Plain text only.",
                    options={"num_predict": 100, "temperature": 0.7}
                )
                
                reply = response['response']
                threading.Thread(target=speech_thread, args=(reply,), daemon=True).start()
                task_queue.task_done()
            else:
                is_thinking = False
                task_queue.task_done()
        except queue.Empty:
            continue

pygame.init()
WIDTH, HEIGHT = 1600, 1000
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.NOFRAME)

hwnd = pygame.display.get_wm_info()["window"]
win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE) | win32con.WS_EX_LAYERED)
win32gui.SetLayeredWindowAttributes(hwnd, win32api.RGB(*TRANSPARENT_COLOR), 0, win32con.LWA_COLORKEY)

try:
    snail_closed = pygame.transform.scale(pygame.image.load("images/SM_closedMouthImage.png"), (300, 300))
    snail_open = pygame.transform.scale(pygame.image.load("images/SM_openMouthImage.png"), (300, 300))
except:
    print("Images missing!")
    exit()

snail_rect = snail_closed.get_rect(center=(1400, 800))

threading.Thread(target=brain_worker, daemon=True).start()
threading.Thread(target=ear_worker, daemon=True).start()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT: running = False
    
    screen.fill(TRANSPARENT_COLOR)
    img = snail_open if is_speaking else snail_closed
    screen.blit(img, snail_rect)
    pygame.display.flip()
    time.sleep(0.03)

pygame.quit()
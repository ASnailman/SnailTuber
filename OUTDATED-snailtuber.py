# import ollama
# import speech_recognition as sr
# import pyttsx3
# import json
# from vosk import Model # <<< IMPORT THE VOSK MODEL CLASS

# # Initialize the speech recognition and text-to-speech engines
# r = sr.Recognizer()
# engine = pyttsx3.init()

# rate = engine.getProperty('rate')
# engine.setProperty('rate', rate + 50)

# # Set up the Ollama model
# model = 'llama3:8b'

# # Path to the Vosk model folder.
# VOSK_MODEL_PATH = "vosk-model"

# print("Initializing the Snailtuber with local Vosk model...")

# # --- FIX: LOAD THE VOSK MODEL ---
# # We now load the model into an object before assigning it.
# try:
#     vosk_model_object = Model(VOSK_MODEL_PATH)
#     r.vosk_model = vosk_model_object
# except Exception as e:
#     print(f"Error loading Vosk model from {VOSK_MODEL_PATH}. Please make sure the path is correct and the model is unzipped.")
#     print(e)
#     exit()

# # Use the microphone as the audio source
# with sr.Microphone() as source:
#     print("Snailtuber is ready. You can speak now.")

#     while True:
#         try:
#             # Adjust for ambient noise and listen for user input
#             r.adjust_for_ambient_noise(source, duration=0.5)
#             print("Listening...")
#             audio = r.listen(source)

#             # Recognize speech using the local Vosk model
#             vosk_result_str = r.recognize_vosk(audio)
#             vosk_result_json = json.loads(vosk_result_str)
#             user_input = vosk_result_json.get("text", "").strip()
            
#             if not user_input:
#                 continue

#             print(f"You said: {user_input}")

#             # Exit the loop if the user says "exit" or "bye"
#             if user_input.lower() in ["exit", "bye", "goodbye"]:
#                 print("Snailtuber: Goodbye!")
#                 engine.say("Goodbye!")
#                 engine.runAndWait()
#                 break

#             # Send the user's input to the Ollama model and get a response
#             response = ollama.generate(model=model, prompt=user_input)
#             snail_response = response['response']

#             print(f"Snailtuber: {snail_response}")

#             # Speak the response aloud
#             engine.say(snail_response)
#             engine.runAndWait()

#         except sr.UnknownValueError:
#             print("Vosk could not understand the audio.")
#             continue

#         except sr.RequestError as e:
#             print(f"Recognizer error; {e}")
#             continue
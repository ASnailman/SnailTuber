import ollama
import speech_recognition as sr
import pyttsx3

# Initialize the speech recognition and text-to-speech engines
r = sr.Recognizer()
engine = pyttsx3.init()

rate = engine.getProperty('rate')
engine.setProperty('rate', rate + 50)

# Set up the Ollama model
model = 'llama3:8b'

print("Initializing the Snailtuber...")
# Use the microphone as the audio source
with sr.Microphone() as source:
    print("Snailtuber is ready. You can speak now.")

    while True:
        try:
            # Adjust for ambient noise and listen for user input
            r.adjust_for_ambient_noise(source, duration=0.5)
            audio = r.listen(source)

            # Convert speech to text using Google's Speech Recognition (requires internet)
            # For a fully offline experience, you would use a local engine like PocketSphinx or Whisper
            user_input = r.recognize_google(audio)
            print(f"You said: {user_input}")

            # Exit the loop if the user says "exit" or "bye"
            if user_input.lower() in ["exit", "bye", "goodbye"]:
                print("Snailtuber: Goodbye!")
                engine.say("Goodbye!")
                engine.runAndWait()
                break

            # Send the user's input to the Ollama model and get a response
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
            continue

        except sr.RequestError as e:
            print(f"Snailtuber: Could not request results; {e}")
            continue
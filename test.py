from RealtimeTTS import TextToAudioStream, SystemEngine

engine = SystemEngine()
stream = TextToAudioStream(engine)

print("Snail is testing its voice...")
stream.feed("Hello. I am a very fast snail.")
stream.play()
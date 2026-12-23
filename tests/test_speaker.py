
import pyttsx3

engine = pyttsx3.init()

engine.setProperty("rate", 150)
engine.setProperty("volume", 1.0)

engine.say("Hello! Smart glove voice system is working.")
engine.runAndWait()

print("Speaker test completed.")

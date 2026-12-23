
from gtts import gTTS
import os

OUTPUT_FOLDER = r"C:\Users\Lenovo\OneDrive\Desktop\ASL-Gesture-Vocalizer\MP3"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

words = {
    "0001": "Hello!",
    "0002": "Yes!",
    "0003": "No!",
    "0004": "Help!",
    "0005": "Stop!"
}

for filename, text in words.items():
    path = os.path.join(OUTPUT_FOLDER, filename + ".mp3")

    speech = gTTS(text=text, lang="en", slow=False)
    speech.save(path)

    print(f"Created: {filename}.mp3 - {text}")

print("\nAll five audio files generated successfully!")


import serial
import time
import joblib
import subprocess
from collections import deque, Counter

PORT = "COM19"
BAUD_RATE = 115200

MODEL_PATH = "models/asl_ABC_random_forest.joblib"

CONFIDENCE_THRESHOLD = 85
STABILITY_THRESHOLD = 80
SPEECH_COOLDOWN = 1.5

print("Loading ASL AI model...")
model = joblib.load(MODEL_PATH)

print("Initializing Windows voice system...")
print("Voice system ready!")

history = deque(maxlen=15)

last_spoken_letter = None
last_speech_time = 0


def speak_letter(letter):
    print(f"\nSPEAKING: {letter}\n")

    command = (
        "Add-Type -AssemblyName System.Speech; "
        "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$s.Volume=100; "
        f"$s.Speak('{letter}')"
    )

    subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        check=False
    )


def read_glove(esp32):
    while True:
        line = esp32.readline().decode(
            "utf-8", errors="ignore"
        ).strip()

        if not line.startswith("Thumb:"):
            continue

        try:
            parts = line.split("|")

            fingers = [
                int(parts[0].split(":")[1]),
                int(parts[1].split(":")[1]),
                int(parts[2].split(":")[1]),
                int(parts[3].split(":")[1]),
                int(parts[4].split(":")[1])
            ]

            mpu_line = esp32.readline().decode(
                "utf-8", errors="ignore"
            ).strip()

            if not mpu_line.startswith("ACC:"):
                continue

            acc_part, gyro_part = mpu_line.split("|")

            acc = [
                int(x) for x in
                acc_part.replace("ACC:", "").split()
            ]

            gyro = [
                int(x) for x in
                gyro_part.replace("GYRO:", "").split()
            ]

            if len(acc) == 3 and len(gyro) == 3:
                return fingers + acc + gyro

        except (ValueError, IndexError):
            continue


try:
    with serial.Serial(PORT, BAUD_RATE, timeout=2) as esp32:
        time.sleep(2)
        esp32.reset_input_buffer()

        print("\nASL AI + VOICE SYSTEM STARTED")
        print("Show A, B or C with your right hand.")
        print("Hold a sign steadily to hear its letter.")
        print("Press Ctrl+C to stop.\n")

        while True:
            readings = read_glove(esp32)

            prediction = model.predict([readings])[0]
            probabilities = model.predict_proba([readings])[0]
            confidence = max(probabilities) * 100

            history.append(prediction)

            stable_letter = Counter(history).most_common(1)[0][0]

            stability = (
                history.count(stable_letter) / len(history)
            ) * 100

            print(
                f"AI: {prediction} | "
                f"Confidence: {confidence:.1f}% | "
                f"Stable: {stable_letter} "
                f"({stability:.0f}%)"
            )

            current_time = time.time()

            if (
                stable_letter != last_spoken_letter
                and stability >= STABILITY_THRESHOLD
                and prediction == stable_letter
                and confidence >= CONFIDENCE_THRESHOLD
                and current_time - last_speech_time >= SPEECH_COOLDOWN
            ):
                speak_letter(stable_letter)

                last_spoken_letter = stable_letter
                last_speech_time = time.time()

except serial.SerialException as error:
    print("Serial connection error:", error)

except KeyboardInterrupt:
    print("\nRecognition stopped.")

except Exception as error:
    print("Error:", error)


import serial
import time
import pygame
import os

PORT = "COM19"
BAUD_RATE = 115200

AUDIO_FOLDER = r"C:\Users\Lenovo\OneDrive\Desktop\ASL-Gesture-Vocalizer\MP3"

THRESHOLDS = {
    "Index": 12293,
    "Middle": 16344,
    "Ring": 15823,
    "Little": 2726
}

GESTURES = {
    ("STRAIGHT", "STRAIGHT", "STRAIGHT", "STRAIGHT"): "HELLO",
    ("BENT", "STRAIGHT", "STRAIGHT", "STRAIGHT"): "YES",
    ("STRAIGHT", "BENT", "STRAIGHT", "STRAIGHT"): "NO",
    ("STRAIGHT", "STRAIGHT", "BENT", "STRAIGHT"): "HELP",
    ("STRAIGHT", "STRAIGHT", "STRAIGHT", "BENT"): "STOP"
}

AUDIO_FILES = {
    "HELLO": "0001.mp3",
    "YES": "0002.mp3",
    "NO": "0003.mp3",
    "HELP": "0004.mp3",
    "STOP": "0005.mp3"
}


def classify_finger(value, threshold):
    return "BENT" if value < threshold else "STRAIGHT"


def parse_readings(line):
    try:
        parts = line.strip().split("|")
        readings = {}

        for part in parts:
            name, value = part.split(":")
            readings[name.strip()] = int(value.strip())

        required = ["Index", "Middle", "Ring", "Little"]

        if not all(finger in readings for finger in required):
            return None

        return readings

    except (ValueError, KeyError):
        return None


def main():
    print("SMART GLOVE - GESTURE RECOGNITION v0.3")
    print("--------------------------------------")

    esp32 = None
    last_gesture = None

    try:
        pygame.mixer.init()

        for filename in AUDIO_FILES.values():
            path = os.path.join(AUDIO_FOLDER, filename)
            if not os.path.isfile(path):
                raise FileNotFoundError(f"Missing audio file: {path}")

        esp32 = serial.Serial(PORT, BAUD_RATE, timeout=2)
        time.sleep(2)

        print("ESP32 connected successfully.")
        print("Laptop audio system ready.")
        print("Recognising gestures...\n")

        while True:
            line = esp32.readline().decode(
                "utf-8", errors="ignore"
            ).strip()

            if not line:
                continue

            readings = parse_readings(line)

            if readings is None:
                continue

            fingers = ["Index", "Middle", "Ring", "Little"]

            pattern = tuple(
                classify_finger(readings[finger], THRESHOLDS[finger])
                for finger in fingers
            )

            gesture = GESTURES.get(pattern, "UNKNOWN")

            print(
                f"Index: {pattern[0]:8} | "
                f"Middle: {pattern[1]:8} | "
                f"Ring: {pattern[2]:8} | "
                f"Little: {pattern[3]:8} | "
                f"Gesture: {gesture}"
            )

            if gesture != last_gesture:
                if gesture in AUDIO_FILES:
                    audio_path = os.path.join(
                        AUDIO_FOLDER, AUDIO_FILES[gesture]
                    )
                    pygame.mixer.music.load(audio_path)
                    pygame.mixer.music.play()
                    print(f"Speaking: {gesture}\n")

                last_gesture = gesture

    except serial.SerialException as error:
        print(f"Serial connection error: {error}")

    except FileNotFoundError as error:
        print(error)

    except KeyboardInterrupt:
        print("\nGesture recognition stopped.")

    finally:
        if esp32 and esp32.is_open:
            esp32.close()
            print("ESP32 disconnected.")

        pygame.mixer.quit()


if __name__ == "__main__":
    main()

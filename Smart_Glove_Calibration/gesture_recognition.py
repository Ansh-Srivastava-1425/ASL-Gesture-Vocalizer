
import serial
import time
import pygame
import os
import re

PORT = "COM19"
BAUD_RATE = 115200

AUDIO_FOLDER = r"C:\Users\Lenovo\OneDrive\Desktop\ASL-Gesture-Vocalizer\MP3"

# Existing thresholds retained temporarily.
# We will update these after fresh calibration.
THRESHOLDS = {
    "Index": 12293,
    "Middle": 16344,
    "Ring": 15823,
    "Little": 2726
}

# Require several matching readings before accepting a gesture.
CONFIRMATION_READINGS = 4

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
    """Extract finger readings even when ACC/GYRO data follows them."""

    try:
        fingers = ["Index", "Middle", "Ring", "Little"]
        readings = {}

        for finger in fingers:
            match = re.search(
                rf"\b{finger}\s*:\s*(-?\d+)",
                line
            )

            if not match:
                return None

            readings[finger] = int(match.group(1))

        return readings

    except (ValueError, TypeError):
        return None


def main():
    print("SMART GLOVE - GESTURE RECOGNITION v0.4")
    print("--------------------------------------")

    esp32 = None
    candidate_gesture = None
    candidate_count = 0
    last_gesture = None

    try:
        pygame.mixer.init()

        for filename in AUDIO_FILES.values():
            path = os.path.join(AUDIO_FOLDER, filename)

            if not os.path.isfile(path):
                raise FileNotFoundError(
                    f"Missing audio file: {path}"
                )

        esp32 = serial.Serial(PORT, BAUD_RATE, timeout=2)
        time.sleep(2)

        print("ESP32 connected successfully.")
        print("Laptop audio system ready.")
        print(f"Gesture confirmation: {CONFIRMATION_READINGS} readings")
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
                classify_finger(
                    readings[finger],
                    THRESHOLDS[finger]
                )
                for finger in fingers
            )

            detected_gesture = GESTURES.get(pattern, "UNKNOWN")

            # Count consecutive matching readings.
            if detected_gesture == candidate_gesture:
                candidate_count += 1
            else:
                candidate_gesture = detected_gesture
                candidate_count = 1

            print(
                f"Index: {pattern[0]:8} | "
                f"Middle: {pattern[1]:8} | "
                f"Ring: {pattern[2]:8} | "
                f"Little: {pattern[3]:8} | "
                f"Detected: {detected_gesture:7} | "
                f"Stable: {candidate_count}/{CONFIRMATION_READINGS}"
            )

            # Accept only after enough consecutive readings.
            if candidate_count >= CONFIRMATION_READINGS:

                if candidate_gesture != last_gesture:

                    if candidate_gesture in AUDIO_FILES:
                        audio_path = os.path.join(
                            AUDIO_FOLDER,
                            AUDIO_FILES[candidate_gesture]
                        )

                        pygame.mixer.music.load(audio_path)
                        pygame.mixer.music.play()

                        print(
                            f"\nSpeaking: {candidate_gesture}\n"
                        )

                    last_gesture = candidate_gesture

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

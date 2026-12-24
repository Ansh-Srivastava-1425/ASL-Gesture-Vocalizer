
import serial
import csv
import time
import os
import glob
from datetime import datetime

PORT = "COM19"
BAUD_RATE = 115200
SAMPLES_PER_SESSION = 100
OUTPUT_FOLDER = "Training_Data"
READING_TIMEOUT = 10


def parse_readings(esp32):
    deadline = time.monotonic() + READING_TIMEOUT

    while time.monotonic() < deadline:
        line = esp32.readline().decode(
            "utf-8", errors="ignore"
        ).strip()

        if not line.startswith("Thumb:"):
            continue

        try:
            parts = line.split("|")
            if len(parts) != 5:
                continue

            fingers = [
                int(part.split(":")[1].strip())
                for part in parts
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
                return fingers, acc, gyro

        except (ValueError, IndexError):
            continue

    raise TimeoutError("No valid sensor reading received within 10 seconds.")


def next_session_number(label):
    pattern = os.path.join(
        OUTPUT_FOLDER, f"asl_{label}_session_*.csv"
    )
    numbers = []

    for filename in glob.glob(pattern):
        try:
            number = int(
                os.path.basename(filename)
                .replace(f"asl_{label}_session_", "")
                .replace(".csv", "")
            )
            numbers.append(number)
        except ValueError:
            pass

    return max(numbers, default=0) + 1


def main():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    print("\n===== ASL MULTI-SESSION DATA COLLECTOR =====")

    label = input("Enter ASL letter: ").strip().upper()

    if len(label) != 1 or not label.isalpha():
        print("Please enter one valid letter from A to Z.")
        return

    try:
        sessions = int(input("Number of sessions: "))
        if sessions < 1:
            raise ValueError
    except ValueError:
        print("Enter a valid positive number.")
        return

    start_session = next_session_number(label)

    print(f"\nLetter: {label}")
    print(f"Sessions: {sessions}")
    print(f"Samples per session: {SAMPLES_PER_SESSION}")
    print(f"First session number: {start_session}")

    input(
        "\nClose Arduino Serial Monitor, connect your glove, "
        "then press ENTER..."
    )

    esp32 = None
    completed_sessions = 0
    total_samples = 0

    try:
        print("\nConnecting to ESP32...")
        esp32 = serial.Serial(PORT, BAUD_RATE, timeout=2)
        time.sleep(2)
        esp32.reset_input_buffer()

        print("ESP32 connected!")

        for session_index in range(sessions):
            session_number = start_session + session_index
            output_file = os.path.join(
                OUTPUT_FOLDER,
                f"asl_{label}_session_{session_number:02d}.csv"
            )

            input(
                f"\nPrepare genuine ASL {label} handshape "
                f"for Session {session_index + 1}/{sessions}."
                "\nPress ENTER when ready..."
            )

            esp32.reset_input_buffer()
            print(f"\nCollecting ASL {label}...")
            print("Keep your handshape consistent.\n")

            collected = 0

            try:
                with open(output_file, "w", newline="") as file:
                    writer = csv.writer(file)
                    writer.writerow([
                        "timestamp", "label",
                        "thumb", "index", "middle",
                        "ring", "little",
                        "ax", "ay", "az",
                        "gx", "gy", "gz"
                    ])
                    file.flush()

                    for collected in range(1, SAMPLES_PER_SESSION + 1):
                        fingers, acc, gyro = parse_readings(esp32)

                        writer.writerow([
                            datetime.now().isoformat(),
                            label, *fingers, *acc, *gyro
                        ])
                        file.flush()

                        if collected % 10 == 0:
                            print(
                                f"Session {session_index + 1}/{sessions}: "
                                f"{collected}/{SAMPLES_PER_SESSION}"
                            )

            except TimeoutError as error:
                print("\nCOLLECTION STOPPED:", error)

            if collected == 0:
                if os.path.exists(output_file):
                    os.remove(output_file)
                print("No samples collected. Empty file removed.")
                break

            total_samples += collected

            if collected == SAMPLES_PER_SESSION:
                completed_sessions += 1
                print(f"\nSession saved: {output_file}")
            else:
                print(f"\nPartial session saved: {output_file}")
                print(f"Samples saved: {collected}")
                break

        print("\n===== COLLECTION SUMMARY =====")
        print(f"Letter: {label}")
        print(f"Completed sessions: {completed_sessions}")
        print(f"Total samples saved: {total_samples}")

    except serial.SerialException as error:
        print("Serial connection error:", error)

    except KeyboardInterrupt:
        print("\nCollection interrupted by user.")

    finally:
        if esp32 is not None and esp32.is_open:
            esp32.close()
            print("ESP32 disconnected.")


if __name__ == "__main__":
    main()

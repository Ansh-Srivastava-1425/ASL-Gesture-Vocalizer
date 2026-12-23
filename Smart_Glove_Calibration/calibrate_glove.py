
import serial
import time
import re
import statistics
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

# ---------------- CONFIGURATION ----------------

PORT = "COM19"
BAUD_RATE = 115200
SAMPLES_PER_POSITION = 30

FINGERS = ["Thumb", "Index", "Middle", "Ring", "Little"]

# ------------------------------------------------


def connect_esp32():
    print("Connecting to ESP32...")

    esp32 = serial.Serial(PORT, BAUD_RATE, timeout=2)
    time.sleep(2)
    esp32.reset_input_buffer()

    print("ESP32 connected successfully!\n")
    return esp32


def read_sensor_data(esp32):
    pattern = (
        r"Thumb:\s*(\d+)\s*\|\s*"
        r"Index:\s*(\d+)\s*\|\s*"
        r"Middle:\s*(\d+)\s*\|\s*"
        r"Ring:\s*(\d+)\s*\|\s*"
        r"Little:\s*(\d+)"
    )

    while True:
        line = esp32.readline().decode(
            "utf-8", errors="replace"
        ).strip()

        match = re.search(pattern, line)

        if match:
            return {
                finger: int(value)
                for finger, value in zip(
                    FINGERS, match.groups()
                )
            }


def collect_samples(esp32, position, finger, raw_data):
    print(f"\nPrepare your {finger} finger: {position}")
    input("Press ENTER when ready...")

    samples = []

    print("Collecting readings...")

    while len(samples) < SAMPLES_PER_POSITION:
        reading = read_sensor_data(esp32)

        value = reading[finger]
        samples.append(value)

        raw_data.append([
            datetime.now(),
            finger,
            position,
            value
        ])

        print(
            f"\rSample {len(samples)}/"
            f"{SAMPLES_PER_POSITION}: {value}",
            end=""
        )

    print("\nCollection completed.")

    return samples


def calculate_statistics(samples):
    return {
        "Average": statistics.mean(samples),
        "Minimum": min(samples),
        "Maximum": max(samples),
        "Std Deviation": statistics.stdev(samples)
    }


def save_to_excel(results, raw_data):
    workbook = Workbook()

    summary = workbook.active
    summary.title = "Calibration Summary"

    summary.append([
        "Finger",
        "Position",
        "Average",
        "Minimum",
        "Maximum",
        "Std Deviation"
    ])

    raw_sheet = workbook.create_sheet("Raw Data")

    raw_sheet.append([
        "Timestamp",
        "Finger",
        "Position",
        "ADC Reading"
    ])

    for finger in FINGERS:
        for position in ["Straight", "Bent"]:
            stats = results[finger][position]

            summary.append([
                finger,
                position,
                round(stats["Average"], 2),
                stats["Minimum"],
                stats["Maximum"],
                round(stats["Std Deviation"], 2)
            ])

    for row in raw_data:
        raw_sheet.append(row)

    for sheet in workbook.worksheets:
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions

        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                "solid", fgColor="1F4E78"
            )
            cell.alignment = Alignment(horizontal="center")

        for column in sheet.columns:
            letter = column[0].column_letter
            sheet.column_dimensions[letter].width = 20

    filename = "Smart_Glove_Calibration.xlsx"
    workbook.save(filename)

    print(f"\nExcel saved: {filename}")


def main():
    esp32 = None

    try:
        esp32 = connect_esp32()

        results = {}
        raw_data = []

        for finger in FINGERS:
            print("\n" + "=" * 45)
            print(f"CALIBRATING: {finger.upper()}")
            print("=" * 45)

            straight = collect_samples(
                esp32, "Straight", finger, raw_data
            )

            bent = collect_samples(
                esp32, "Bent", finger, raw_data
            )

            results[finger] = {
                "Straight": calculate_statistics(straight),
                "Bent": calculate_statistics(bent)
            }

        save_to_excel(results, raw_data)

        print("\nCalibration completed successfully!")

    except KeyboardInterrupt:
        print("\nCalibration cancelled.")

    except serial.SerialException as error:
        print(f"\nSerial error: {error}")

    finally:
        if esp32 and esp32.is_open:
            esp32.close()
            print("ESP32 disconnected.")


if __name__ == "__main__":
    main()

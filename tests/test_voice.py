import serial
import time

esp32 = serial.Serial("COM19", 115200, timeout=1)

time.sleep(2)
esp32.reset_input_buffer()

esp32.write(b"PLAY:1\n")

print("HELLO command sent!")

time.sleep(1)

print("\nESP32 responses:")

end_time = time.time() + 3

while time.time() < end_time:
    if esp32.in_waiting:
        line = esp32.readline().decode(errors="ignore").strip()
        if line:
            print(line)

esp32.close()
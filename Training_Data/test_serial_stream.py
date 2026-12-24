import serial
import time

s = serial.Serial("COM19", 115200, timeout=2)
time.sleep(2)
s.reset_input_buffer()
count = 0
end_time = time.time() + 20
print("Monitoring ESP32 for 20 seconds...\n")
while time.time() < end_time:
    line = s.readline().decode("utf-8", errors="ignore").strip()
    if line.startswith("Thumb:"):
        mpu = s.readline().decode("utf-8", errors="ignore").strip()
        if mpu.startswith("ACC:"):
            count += 1
            if count <= 5:
                print("Valid pair:", count)
                print(line)
                print(mpu, "\n")
print("Total valid pairs:", count)
s.close()

#include <Wire.h>

TwoWire MPUWire = TwoWire(1);

const int MPU_ADDR = 0x68;
const int CALIBRATION_SAMPLES = 500;

long gyroXOffset = 0;
long gyroYOffset = 0;
long gyroZOffset = 0;

void setup() {
  Serial.begin(115200);

  MPUWire.begin(19, 18);

  // Wake up MPU6050
  MPUWire.beginTransmission(MPU_ADDR);
  MPUWire.write(0x6B);
  MPUWire.write(0);
  MPUWire.endTransmission();

  Serial.println("MPU6050 Calibration");
  Serial.println("Keep the sensor completely still...");

  delay(2000);

  long sumX = 0;
  long sumY = 0;
  long sumZ = 0;

  for (int i = 0; i < CALIBRATION_SAMPLES; i++) {
    MPUWire.beginTransmission(MPU_ADDR);
    MPUWire.write(0x43);
    MPUWire.endTransmission(false);

    MPUWire.requestFrom(MPU_ADDR, 6, true);

    if (MPUWire.available() == 6) {
      int16_t gx = (MPUWire.read() << 8) | MPUWire.read();
      int16_t gy = (MPUWire.read() << 8) | MPUWire.read();
      int16_t gz = (MPUWire.read() << 8) | MPUWire.read();

      sumX += gx;
      sumY += gy;
      sumZ += gz;
    }

    delay(5);
  }

  gyroXOffset = sumX / CALIBRATION_SAMPLES;
  gyroYOffset = sumY / CALIBRATION_SAMPLES;
  gyroZOffset = sumZ / CALIBRATION_SAMPLES;

  Serial.println("Calibration complete!");
  Serial.print("X Offset: "); Serial.println(gyroXOffset);
  Serial.print("Y Offset: "); Serial.println(gyroYOffset);
  Serial.print("Z Offset: "); Serial.println(gyroZOffset);
}

void loop() {
  MPUWire.beginTransmission(MPU_ADDR);
  MPUWire.write(0x43);
  MPUWire.endTransmission(false);

  MPUWire.requestFrom(MPU_ADDR, 6, true);

  if (MPUWire.available() == 6) {
    int16_t gx = (MPUWire.read() << 8) | MPUWire.read();
    int16_t gy = (MPUWire.read() << 8) | MPUWire.read();
    int16_t gz = (MPUWire.read() << 8) | MPUWire.read();

    Serial.print("GYRO: ");
    Serial.print(gx - gyroXOffset);
    Serial.print(" | ");
    Serial.print(gy - gyroYOffset);
    Serial.print(" | ");
    Serial.println(gz - gyroZOffset);
  }

  delay(300);
}
#include <Wire.h>

TwoWire MPUWire = TwoWire(1);

void setup() {
  Serial.begin(115200);
  MPUWire.begin(19, 18);

  MPUWire.beginTransmission(0x68);
  MPUWire.write(0x6B);
  MPUWire.write(0);
  MPUWire.endTransmission();

  Serial.println("MPU6050 Sensor Test Started");
}

void loop() {
  MPUWire.beginTransmission(0x68);
  MPUWire.write(0x3B);
  MPUWire.endTransmission(false);

  MPUWire.requestFrom(0x68, 14, true);

  if (MPUWire.available() == 14) {
    int16_t ax = MPUWire.read() << 8 | MPUWire.read();
    int16_t ay = MPUWire.read() << 8 | MPUWire.read();
    int16_t az = MPUWire.read() << 8 | MPUWire.read();

    int16_t temp = MPUWire.read() << 8 | MPUWire.read();

    int16_t gx = MPUWire.read() << 8 | MPUWire.read();
    int16_t gy = MPUWire.read() << 8 | MPUWire.read();
    int16_t gz = MPUWire.read() << 8 | MPUWire.read();

    Serial.print("ACC: ");
    Serial.print(ax); Serial.print(" | ");
    Serial.print(ay); Serial.print(" | ");
    Serial.print(az);

    Serial.print("    GYRO: ");
    Serial.print(gx); Serial.print(" | ");
    Serial.print(gy); Serial.print(" | ");
    Serial.println(gz);
  }

  delay(300);
}

#include <Wire.h>
#include <Adafruit_ADS1X15.h>

Adafruit_ADS1115 ads;
TwoWire MPUWire = TwoWire(1);

#define LITTLE 25
#define MPU_ADDR 0x68

void setup() {
  Serial.begin(115200);

  // ADS1115 - Four flex sensors
  Wire.begin(21, 22);

  if (!ads.begin(0x48)) {
    Serial.println("ADS1115 NOT DETECTED!");
    while (1);
  }

  ads.setGain(GAIN_ONE);

  // MPU6050 - Separate I2C bus
  MPUWire.begin(19, 18);

  MPUWire.beginTransmission(MPU_ADDR);
  MPUWire.write(0x6B);
  MPUWire.write(0);

  if (MPUWire.endTransmission() != 0) {
    Serial.println("MPU6050 NOT DETECTED!");
    while (1);
  }

  Serial.println("COMPLETE GLOVE TEST STARTED");
}

void loop() {

  // Read five flex sensors
  int16_t thumb  = ads.readADC_SingleEnded(0);
  int16_t index  = ads.readADC_SingleEnded(1);
  int16_t middle = ads.readADC_SingleEnded(2);
  int16_t ring   = ads.readADC_SingleEnded(3);
  int little = analogRead(LITTLE);

  // Read MPU6050
  MPUWire.beginTransmission(MPU_ADDR);
  MPUWire.write(0x3B);
  MPUWire.endTransmission(false);

  MPUWire.requestFrom(MPU_ADDR, 14, true);

  if (MPUWire.available() == 14) {

    int16_t ax = MPUWire.read() << 8 | MPUWire.read();
    int16_t ay = MPUWire.read() << 8 | MPUWire.read();
    int16_t az = MPUWire.read() << 8 | MPUWire.read();

    MPUWire.read();
    MPUWire.read();

    int16_t gx = MPUWire.read() << 8 | MPUWire.read();
    int16_t gy = MPUWire.read() << 8 | MPUWire.read();
    int16_t gz = MPUWire.read() << 8 | MPUWire.read();

    // Five flex sensor readings - Python calibration format
    Serial.print("Thumb: ");
    Serial.print(thumb);

    Serial.print(" | Index: ");
    Serial.print(index);

    Serial.print(" | Middle: ");
    Serial.print(middle);

    Serial.print(" | Ring: ");
    Serial.print(ring);

    Serial.print(" | Little: ");
    Serial.println(little);

    // MPU6050 readings - separate line
    Serial.print("ACC: ");
    Serial.print(ax);
    Serial.print(" ");
    Serial.print(ay);
    Serial.print(" ");
    Serial.print(az);

    Serial.print(" | GYRO: ");
    Serial.print(gx);
    Serial.print(" ");
    Serial.print(gy);
    Serial.print(" ");
    Serial.println(gz);
  }

  delay(250);
}

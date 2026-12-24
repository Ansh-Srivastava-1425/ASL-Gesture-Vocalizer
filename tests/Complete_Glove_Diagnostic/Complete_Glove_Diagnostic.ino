#include <Wire.h>
#include <Adafruit_ADS1X15.h>

Adafruit_ADS1115 ads;
TwoWire MPUWire = TwoWire(1);

#define LITTLE 25
#define MPU_ADDR 0x68

bool mpuDetected = false;

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("COMBINED SENSOR DIAGNOSTIC");

  // ADS1115
  Wire.begin(21, 22);
  Wire.setClock(100000);

  if (!ads.begin(0x48)) {
    Serial.println("ADS1115 NOT DETECTED!");
    while (1) {
      delay(1000);
    }
  }

  ads.setGain(GAIN_ONE);
  Serial.println("ADS1115 DETECTED!");

  // MPU6050
  MPUWire.begin(19, 18);
  MPUWire.setClock(100000);
  MPUWire.beginTransmission(MPU_ADDR);
  MPUWire.write(0x6B);
  MPUWire.write(0);

  mpuDetected = (MPUWire.endTransmission() == 0);

  if (mpuDetected) {
    Serial.println("MPU6050 DETECTED!");
  } else {
    Serial.println("MPU6050 NOT DETECTED!");
  }

  Serial.println("STARTING SENSOR READINGS...");
}

void loop() {
  // Read flex sensors
  int16_t thumb = ads.readADC_SingleEnded(0);
  int16_t index = ads.readADC_SingleEnded(1);
  int16_t middle = ads.readADC_SingleEnded(2);
  int16_t ring = ads.readADC_SingleEnded(3);
  int little = analogRead(LITTLE);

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

  // Read MPU6050 independently
  if (mpuDetected) {
    MPUWire.beginTransmission(MPU_ADDR);
    MPUWire.write(0x3B);

    if (MPUWire.endTransmission(false) == 0) {
      int received = MPUWire.requestFrom(MPU_ADDR, 14, true);

      if (received == 14) {
        int16_t ax = (MPUWire.read() << 8) | MPUWire.read();
        int16_t ay = (MPUWire.read() << 8) | MPUWire.read();
        int16_t az = (MPUWire.read() << 8) | MPUWire.read();

        MPUWire.read();
        MPUWire.read();

        int16_t gx = (MPUWire.read() << 8) | MPUWire.read();
        int16_t gy = (MPUWire.read() << 8) | MPUWire.read();
        int16_t gz = (MPUWire.read() << 8) | MPUWire.read();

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
      } else {
        Serial.println("MPU6050 DATA READ FAILED");
      }
    } else {
      Serial.println("MPU6050 REGISTER ACCESS FAILED");
    }
  }

  delay(250);
}
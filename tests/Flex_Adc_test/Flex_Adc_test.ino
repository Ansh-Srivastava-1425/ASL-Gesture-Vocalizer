#include <Wire.h>
#include <Adafruit_ADS1X15.h>

Adafruit_ADS1115 ads;

#define LITTLE 25

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);

  if (!ads.begin(0x48)) {
    Serial.println("ADS1115 not detected!");
    while (1);
  }

  ads.setGain(GAIN_ONE);

  Serial.println("ASL Glove - ADC Test Started");
}

void loop() {
  int16_t thumb  = ads.readADC_SingleEnded(0);
  int16_t index  = ads.readADC_SingleEnded(1);
  int16_t middle = ads.readADC_SingleEnded(2);
  int16_t ring   = ads.readADC_SingleEnded(3);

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

  delay(300);
}
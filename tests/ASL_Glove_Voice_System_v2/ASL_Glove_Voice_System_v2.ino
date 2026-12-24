
#include <Wire.h>
#include <Adafruit_ADS1X15.h>
#include <DFRobotDFPlayerMini.h>

Adafruit_ADS1115 ads;
DFRobotDFPlayerMini player;

TwoWire MPUWire = TwoWire(1);

#define LITTLE 25
#define MP3_RX 26
#define MP3_TX 27
#define MPU_ADDR 0x68

String command = "";
bool mpuDetected = false;
bool playerReady = false;

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("ASL GLOVE VOICE SYSTEM");

  // ADS1115
  Wire.begin(21, 22);
  Wire.setClock(100000);

  if (!ads.begin(0x48)) {
    Serial.println("ADS1115 NOT DETECTED!");
    while (true) delay(1000);
  }

  ads.setGain(GAIN_ONE);
  Serial.println("ADS1115 READY!");

  // MPU6050 on separate I2C bus
  MPUWire.begin(19, 18);
  MPUWire.setClock(100000);

  MPUWire.beginTransmission(MPU_ADDR);
  MPUWire.write(0x6B);
  MPUWire.write(0);

  mpuDetected = (MPUWire.endTransmission() == 0);

  Serial.println(mpuDetected ?
    "MPU6050 READY!" : "MPU6050 NOT DETECTED!");

  // TF-16P voice module
  Serial2.begin(9600, SERIAL_8N1, MP3_RX, MP3_TX);

  Serial.println("Initialising voice module...");

  playerReady = player.begin(Serial2);

  if (playerReady) {
    player.volume(25);
    Serial.println("Voice module ready!");
  } else {
    Serial.println("Voice module not detected!");
  }

  Serial.println("ASL Glove Voice System Started");
}

void loop() {
  // Read five flex sensors
  int16_t thumb = ads.readADC_SingleEnded(0);
  int16_t index = ads.readADC_SingleEnded(1);
  int16_t middle = ads.readADC_SingleEnded(2);
  int16_t ring = ads.readADC_SingleEnded(3);
  int little = analogRead(LITTLE);

  // Always print finger readings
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

  // Receive commands from Python
  while (Serial.available()) {
    char incoming = Serial.read();

    if (incoming == '\n') {
      command.trim();

      if (command.startsWith("PLAY:") && playerReady) {
        int track = command.substring(5).toInt();

        if (track >= 1 && track <= 5) {
          player.playMp3Folder(track);
          Serial.print("Playing track: ");
          Serial.println(track);
        }
      }

      command = "";
    } else {
      command += incoming;
    }
  }

  delay(250);
}

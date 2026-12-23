
#include <Wire.h>
#include <Adafruit_ADS1X15.h>
#include <DFRobotDFPlayerMini.h>

Adafruit_ADS1115 ads;
DFRobotDFPlayerMini player;

// Finger sensor
#define LITTLE 25

// TF-16P connections
#define MP3_RX 26  // ESP32 receives from module TX
#define MP3_TX 27  // ESP32 sends to module RX

String command = "";

void setup() {
  Serial.begin(115200);

  // Start MP3 module communication
  Serial2.begin(9600, SERIAL_8N1, MP3_RX, MP3_TX);

  Wire.begin(21, 22);

  if (!ads.begin(0x48)) {
    Serial.println("ADS1115 not detected!");
    while (1);
  }

  ads.setGain(GAIN_ONE);

  // Initialise TF-16P
  Serial.println("Initialising voice module...");

  if (player.begin(Serial2)) {
    player.volume(25);  // Volume: 0 to 30
    Serial.println("Voice module ready!");
  } else {
    Serial.println("Voice module not detected!");
  }

  Serial.println("ASL Glove Voice System Started");
}

void loop() {

  // Read all five sensors
  int16_t thumb  = ads.readADC_SingleEnded(0);
  int16_t index  = ads.readADC_SingleEnded(1);
  int16_t middle = ads.readADC_SingleEnded(2);
  int16_t ring   = ads.readADC_SingleEnded(3);

  int little = analogRead(LITTLE);

  // Preserve original sensor output format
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

  // Receive voice commands from Python
  while (Serial.available()) {
    char incoming = Serial.read();

    if (incoming == '\n') {
      command.trim();

      if (command.startsWith("PLAY:")) {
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

  delay(300);
}

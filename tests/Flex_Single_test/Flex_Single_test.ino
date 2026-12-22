
#define FLEX_SENSOR_PIN 35

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("ASL Gesture Vocalizer");
  Serial.println("Flex Sensor Test Started");
}

void loop() {
  int sensorValue = analogRead(FLEX_SENSOR_PIN);

  Serial.print("Flex Sensor Value: ");
  Serial.println(sensorValue);

  delay(200);
}

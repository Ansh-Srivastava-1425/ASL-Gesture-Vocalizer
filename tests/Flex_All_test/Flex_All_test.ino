#define THUMB 34
#define INDEX 35
#define MIDDLE 32
#define RING 33
#define LITTLE 25

void setup() {
  Serial.begin(115200);
}

void loop() {
  Serial.print("Thumb: ");
  Serial.print(analogRead(THUMB));

  Serial.print(" | Index: ");
  Serial.print(analogRead(INDEX));

  Serial.print(" | Middle: ");
  Serial.print(analogRead(MIDDLE));

  Serial.print(" | Ring: ");
  Serial.print(analogRead(RING));

  Serial.print(" | Little: ");
  Serial.println(analogRead(LITTLE));

  delay(300);
}
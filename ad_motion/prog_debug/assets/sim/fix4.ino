const int LEDS[] = {2, 3, 4, 5};
int count = 0;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) {
    pinMode(LEDS[i], OUTPUT);
  }
  String name = "Robot";
  Serial.println(name);
  int total = 0;
  for (int step = 0; step < 4; step++) {
    total = total + 10000;
  }
  Serial.print("Total ms: ");
  Serial.println(total);
}

void loop() {
  if (count < 10) {
    count++;
    Serial.print("Count: ");
    Serial.println(count);
    if (count == 5) {
      Serial.println("Halfway");
    }
  }
  for (int i = 0; i <= 4; i++) {
    Serial.print("pin ");
    Serial.println(LEDS[i]);
    digitalWrite(LEDS[i], HIGH);
    delay(150);
    digitalWrite(LEDS[i], LOW);
  }
}

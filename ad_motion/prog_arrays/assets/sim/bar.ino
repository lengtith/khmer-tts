const int PINS[] = {7, 6, 5, 4, 3, 2};
const int LEN = sizeof(PINS) / sizeof(PINS[0]);

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < LEN; i++) {
    pinMode(PINS[i], OUTPUT);
  }
}

void loop() {
  for (int i = 0; i < LEN; i++) {
    digitalWrite(PINS[i], HIGH);
    Serial.println(i + 1);
    delay(250);
  }
  for (int i = LEN - 1; i >= 0; i--) {
    digitalWrite(PINS[i], LOW);
    delay(250);
  }
}

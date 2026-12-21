const int BUTTON_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  Serial.println("Press the button");
}

void loop() {
  if (digitalRead(BUTTON_PIN) == LOW) {
    countPress();
    delay(300);
  }
}

void countPress() {
  static int count = 0;
  count++;
  Serial.println(count);
}

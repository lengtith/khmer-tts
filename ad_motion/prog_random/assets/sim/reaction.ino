const int BUTTON = 2;
const int LED = 13;

void setup() {
  Serial.begin(9600);
  pinMode(BUTTON, INPUT_PULLUP);
  pinMode(LED, OUTPUT);
  randomSeed(analogRead(A0));
}

void loop() {
  Serial.println("Get ready...");
  digitalWrite(LED, LOW);
  bool ledOn = false;
  unsigned long waitTime = random(1000, 5001);
  unsigned long start = millis();
  while (millis() - start < waitTime) {
    if (digitalRead(BUTTON) == LOW && !ledOn) {
      Serial.println("Too early!");
      delay(1000);
      return;
    }
  }
  digitalWrite(LED, HIGH);
  ledOn = true;
  unsigned long t0 = millis();
  while (digitalRead(BUTTON) == HIGH) {
  }
  Serial.print("Reaction: ");
  Serial.print(millis() - t0);
  Serial.println(" ms");
  delay(2000);
}

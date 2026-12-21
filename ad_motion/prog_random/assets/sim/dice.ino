const int BUTTON = 2;

void setup() {
  Serial.begin(9600);
  pinMode(BUTTON, INPUT_PULLUP);
  randomSeed(analogRead(A0));
  Serial.println("Press to roll");
}

void loop() {
  if (digitalRead(BUTTON) == LOW) {
    int roll = random(1, 7);
    Serial.print("You rolled ");
    Serial.println(roll);
    delay(300);
  }
}

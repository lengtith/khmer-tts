void setup() {
  // runs once
  pinMode(13, OUTPUT);
}

void loop() {
  // runs over and over
  digitalWrite(13, HIGH);
  delay(1000);
  digitalWrite(13, LOW);
  delay(1000);
}

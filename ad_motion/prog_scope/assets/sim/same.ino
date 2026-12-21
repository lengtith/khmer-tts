void setup() {
  Serial.begin(9600);
}

void loop() {
  int b = 5;
  for (int a = 0; a < 3; a++) {
    int b = 2;
    Serial.println(b);
  }
  Serial.println(b);
  delay(1000);
}

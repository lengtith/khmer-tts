void setup() {
  Serial.begin(9600);
  Serial.println("Send a number");
}

void loop() {
  if (Serial.available() > 0) {
    int n = Serial.parseInt();
    while (Serial.available() > 0) {
      Serial.read();
    }
    Serial.print(n);
    Serial.print(" x 2 = ");
    Serial.println(n * 2);
  }
}

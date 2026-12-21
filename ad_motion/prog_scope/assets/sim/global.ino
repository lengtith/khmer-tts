int i = 3;

void setup() {
  Serial.begin(9600);
  Serial.println(i);
}

void loop() {
  i++;
  Serial.println(i);
  delay(1000);
}

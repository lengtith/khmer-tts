long n = 32760;

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(n);
  n++;
  delay(400);
}

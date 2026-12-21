int i = 3;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int a = 0;
  a++;
  Serial.println(a);
  delay(1000);
}

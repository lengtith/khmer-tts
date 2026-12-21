int i = 3;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int a = 3;
  int b = 5;
  Serial.println(add(a, b));
  delay(1000);
}

int add(int x, int y) {
  Serial.print(x);
  Serial.print(" + ");
  Serial.println(y);
  return x + y;
}

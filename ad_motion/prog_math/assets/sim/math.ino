int a;
float f;

void setup()
{
  Serial.begin(9600);
  delay(1000);
  a = 3 + 4;
  Serial.println(a);
  delay(1000);
  a = a + 3;
  Serial.println(a);
  delay(1000);
  a = 2 - 10;
  Serial.println(a);
  delay(1000);
  a = 3 * 5;
  Serial.println(a);
  delay(1000);
  a = 10 / 3;
  Serial.println(a);
  delay(1000);
  f = 10.0 / 3;
  Serial.println(f);
  delay(1000);
  a = 10 % 3;
  Serial.println(a);
  delay(1000);
  a = 4 * 3 / (2 + 4) + 1;
  Serial.println(a);
}

void loop()
{
}

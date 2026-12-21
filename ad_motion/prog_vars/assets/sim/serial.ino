int a = 42;
char b = 'g';

void setup()
{
  Serial.begin(9600);
}

void loop()
{
  Serial.print(a);
  Serial.println(b);
  delay(1000);
}

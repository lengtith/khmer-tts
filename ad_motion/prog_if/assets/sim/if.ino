int a;
int b = 2;

void setup()
{
  Serial.begin(9600);
  delay(1000);
  a = 3;
  Serial.print("a = 3: ");
  if (a < 5) {
    Serial.println("less than 5");
  } else if (a == 5) {
    Serial.println("equal to 5");
  } else {
    Serial.println("greater than 5");
  }
  delay(1000);
  a = 5;
  Serial.print("a = 5: ");
  if (a < 5) {
    Serial.println("less than 5");
  } else if (a == 5) {
    Serial.println("equal to 5");
  } else {
    Serial.println("greater than 5");
  }
  delay(1000);
  a = 11;
  Serial.print("a = 11: ");
  if (a < 5) {
    Serial.println("less than 5");
  } else if (a == 5) {
    Serial.println("equal to 5");
  } else {
    Serial.println("greater than 5");
  }
  delay(1000);
  Serial.print("a = 5 (bug): ");
  if (a = 5) {
    Serial.println("equal to 5");
  }
  Serial.print("now a = ");
  Serial.println(a);
  delay(1000);
  a = 11;
  Serial.print("AND: ");
  if ((a != 5) && (b > 3)) {
    Serial.println("true");
  } else {
    Serial.println("false");
  }
  delay(1000);
  Serial.print("OR: ");
  if ((a != 5) || (b > 3)) {
    Serial.println("true");
  } else {
    Serial.println("false");
  }
}

void loop()
{
}

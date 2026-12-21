int i;
int a;

void setup()
{
  Serial.begin(9600);
  delay(1000);
  Serial.println("-- while --");
  i = 0;
  while (i < 3) {
    Serial.println("Hello world");
    i = i + 1;
    delay(400);
  }
  Serial.println("done");
  delay(1200);
  Serial.println("-- for --");
  for (i = 0; i < 3; i++) {
    Serial.println("Hello world");
    delay(400);
  }
  Serial.println("done");
  delay(1200);
  Serial.println("-- do while --");
  i = 0;
  do {
    Serial.println("Hello world");
    delay(400);
  } while (i != 0);
  Serial.println("done");
  delay(1200);
  Serial.println("-- break --");
  a = 0;
  i = 0;
  while (i < 3) {
    if (a == 2) {
      break;
    }
    Serial.println("Hello world");
    a++;
    i++;
    delay(400);
  }
  Serial.println("done");
  delay(1200);
  Serial.println("-- continue --");
  a = 0;
  i = 0;
  while (i < 3) {
    Serial.println("Hello world");
    a++;
    if (a == 2) {
      continue;
    }
    i++;
    delay(400);
  }
  Serial.println("done");
  delay(1200);
  Serial.println("-- forever --");
  i = 0;
  while (i < 3) {
    Serial.println("Hello world");
    delay(150);
  }
}

void loop()
{
}

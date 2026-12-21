int mode = 1;
int blinks = 0;

void setup()
{
  pinMode(11, OUTPUT);
  pinMode(12, OUTPUT);
  pinMode(13, OUTPUT);
  Serial.begin(9600);
}

void loop()
{
  blinks = 0;
  if (mode == 1) {
    for (int r = 0; r < 3; r++) {
      chase();
    }
    Serial.print("Mode 1: chase x3, total blinks: ");
  } else {
    blinkAll(2);
    Serial.print("Mode 2: blinkAll x2, total blinks: ");
  }
  Serial.println(blinks);
  mode = mode + 1;
  if (mode > 2) {
    mode = 1;
  }
  delay(1000);
}

void chase()
{
  digitalWrite(11, HIGH);
  delay(200);
  digitalWrite(11, LOW);
  digitalWrite(12, HIGH);
  delay(200);
  digitalWrite(12, LOW);
  digitalWrite(13, HIGH);
  delay(200);
  digitalWrite(13, LOW);
  blinks = blinks + 3;
}

void blinkAll(int times)
{
  for (int i = 0; i < times; i++) {
    digitalWrite(11, HIGH);
    digitalWrite(12, HIGH);
    digitalWrite(13, HIGH);
    delay(300);
    digitalWrite(11, LOW);
    digitalWrite(12, LOW);
    digitalWrite(13, LOW);
    delay(300);
    blinks = blinks + 3;
  }
}

int myArray[10];

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 10; i++) {
    myArray[i] = i * 5;
  }
  Serial.println(myArray[3] + 3);
}

void loop() {
  for (int i = 0; i < 10; i++) {
    Serial.print(myArray[i]);
    Serial.print(" ");
  }
  Serial.println();
  delay(1000);
}

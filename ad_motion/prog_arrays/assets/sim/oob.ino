int myArray[10];

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 10; i++) {
    myArray[i] = i * 5;
  }
  Serial.println(myArray[-1]);
  Serial.println(myArray[10]);
}

void loop() {
}

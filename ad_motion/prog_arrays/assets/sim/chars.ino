char myArray[] = "Hello";

void setup() {
  Serial.begin(9600);
  Serial.println(sizeof(myArray));
  for (int i = 0; i < 10; i++) {
    if (myArray[i] == '\0') {
      break;
    }
    Serial.print(myArray[i]);
  }
  Serial.println();
  Serial.println(myArray);
}

void loop() {
}

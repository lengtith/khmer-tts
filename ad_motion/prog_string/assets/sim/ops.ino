void setup() {
  Serial.begin(9600);
  String myString = "Hello";
  Serial.println(myString);
  Serial.println(myString.charAt(1));
  myString.concat(" Cambodia");
  Serial.println(myString);
  myString.toUpperCase();
  Serial.println(myString);
  Serial.println(myString.length());
  Serial.println(myString.indexOf(' '));
  Serial.println(myString.substring(6));
  String num = "  512\n";
  num.trim();
  Serial.println(num.toInt() + 1);
  Serial.println(myString == "HELLO CAMBODIA");
}

void loop() {
}

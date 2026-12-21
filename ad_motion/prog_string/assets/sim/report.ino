const int LIGHT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int value = analogRead(LIGHT_PIN);
  String label;
  if (value > 500) {
    label = "Bright";
  } else {
    label = "Dark";
  }
  Serial.println("Light " + String(value) + " (" + label + ")");
  delay(1000);
}

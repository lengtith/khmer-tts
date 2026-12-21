const int LED = 13;
const int BUZZER = 8;

void setup() {
  Serial.begin(9600);
  pinMode(LED, OUTPUT);
  Serial.println("Ready. Send ? for help");
}

void loop() {
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    switch (cmd.charAt(0)) {
      case '1':
        digitalWrite(LED, HIGH);
        Serial.println("LED on");
        break;
      case '0':
        digitalWrite(LED, LOW);
        Serial.println("LED off");
        break;
      case '?':
        Serial.println("1 = on, 0 = off, b3 = beep 3 times");
        break;
      case 'b': {
        int n = cmd.substring(1).toInt();
        for (int i = 0; i < n; i++) {
          tone(BUZZER, 880, 150);
          delay(300);
        }
        Serial.println("Beep x" + String(n));
        break;
      }
      default:
        Serial.println("Unknown: " + cmd);
    }
  }
}

const int BUZZER = 8;
int notes[] = {262, 262, 392, 392, 440, 440, 392};
int durations[] = {300, 300, 300, 300, 300, 300, 600};

void playMelody(int n[], int d[], int len) {
  for (int i = 0; i < len; i++) {
    Serial.println(n[i]);
    tone(BUZZER, n[i], d[i]);
    delay(d[i] * 1.3);
  }
}

void setup() {
  Serial.begin(9600);
  int len = sizeof(notes) / sizeof(notes[0]);
  playMelody(notes, durations, len);
}

void loop() {
}

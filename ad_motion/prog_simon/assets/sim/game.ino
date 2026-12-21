const int LEDS[] = {5, 4, 3, 2};        // red, green, blue, yellow
const int BUTTONS[] = {11, 10, 9, 8};
const int NOTES[] = {262, 330, 392, 523};
const int BUZZER = 12;

int sequence[100];
int level = 0;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) {
    pinMode(LEDS[i], OUTPUT);
    pinMode(BUTTONS[i], INPUT_PULLUP);
  }
  Serial.println("Press any button to start");
  waitButton();
  randomSeed(micros());
}

void loop() {
  sequence[level] = random(4);
  level++;
  Serial.print("Round ");
  Serial.print(level);
  Serial.print(": ");
  for (int i = 0; i < level; i++) {
    Serial.print(sequence[i]);
    Serial.print(" ");
  }
  Serial.println();
  delay(600);
  showSequence();
  Serial.println("Your turn");

  bool correct = true;
  for (int i = 0; i < level; i++) {
    int pressed = waitButton();
    if (pressed != sequence[i]) {
      correct = false;
      break;
    }
  }
  if (!correct) {
    gameOver();
  }
  delay(500);
}

void playColor(int c) {
  digitalWrite(LEDS[c], HIGH);
  tone(BUZZER, NOTES[c], 300);
  delay(300);
  digitalWrite(LEDS[c], LOW);
  delay(150);
}

void showSequence() {
  for (int i = 0; i < level; i++) {
    playColor(sequence[i]);
  }
}

int waitButton() {
  while (true) {
    for (int i = 0; i < 4; i++) {
      if (digitalRead(BUTTONS[i]) == LOW) {
        playColor(i);
        while (digitalRead(BUTTONS[i]) == LOW) {
        }
        return i;
      }
    }
  }
}

void gameOver() {
  tone(BUZZER, 110, 800);
  Serial.print("Game over! Score: ");
  Serial.println(level - 1);
  level = 0;
  delay(1500);
  Serial.println("Press any button to start");
  waitButton();
}

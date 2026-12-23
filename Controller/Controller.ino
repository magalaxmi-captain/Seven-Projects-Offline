// Uno R3. One command per line, 0..255 PWM or 256 alarm.
unsigned long lastPacket;
int value = 0;
bool digits = false;
void output(int n) {
  analogWrite(9, n <= 255 ? n : 0);
  if (n == 256) tone(8, 2300);
  else noTone(8);
}
void setup() {
  pinMode(8, OUTPUT);
  pinMode(9, OUTPUT);
  Serial.begin(115200);
  output(0);
}
void loop() {
  while (Serial.available()) {
    int b = Serial.read();
    if (b >= '0' && b <= '9') {
      digits = true;
      value = min(999, value * 10 + b - '0');
    } else {
      if (digits && b == '\n' && value <= 256) {
        output(value);
        lastPacket = millis();
        Serial.println(value);
      }
      digits = false;
      value = 0;
    }
  }
  if (millis() - lastPacket > 1500) {
    output(0);
    lastPacket = millis();
  }
}

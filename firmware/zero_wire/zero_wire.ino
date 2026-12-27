// Uno R3 only. Check the module labels before applying power.
const byte supply = 8, trig = 9, echo = 10, groundPin = 11;
unsigned long lastPing, lastBlink;
unsigned int halfPeriod;
bool light;

void setup() {
  pinMode(groundPin, OUTPUT);
  digitalWrite(groundPin, LOW);
  pinMode(trig, OUTPUT);
  pinMode(echo, INPUT);
  pinMode(supply, OUTPUT);
  digitalWrite(supply, HIGH);
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  unsigned long now = millis();
  if (now - lastPing >= 100) {
    lastPing = now;
    digitalWrite(trig, HIGH);
    delayMicroseconds(10);
    digitalWrite(trig, LOW);
    unsigned long us = pulseIn(echo, HIGH, 25000UL);
    unsigned int cm = (us + 29) / 58;
    if (us < 116 || cm > 400) {
      Serial.println(F("-- cm [....................] NO READING"));
      halfPeriod = 0;
      light = false;
    } else {
      halfPeriod = map(min(cm, 150U), 2, 150, 55, 700);
      byte bars = map(min(cm, 150U), 2, 150, 20, 1);
      Serial.print(cm);
      Serial.print(F(" cm ["));
      for (byte i = 0; i < 20; ++i) Serial.print(i < bars ? '#' : '.');
      Serial.print(F("] "));
      Serial.println(cm <= 20 ? F("ALERT") : cm <= 80 ? F("TRACK") : F("CLEAR"));
    }
  }
  if (halfPeriod && now - lastBlink >= halfPeriod) {
    light = !light;
    lastBlink = now;
  }
  digitalWrite(LED_BUILTIN, light);
}

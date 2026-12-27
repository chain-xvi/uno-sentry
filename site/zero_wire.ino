// Uno Sentry | Arduino Uno R3 (5 V) | Serial Monitor 115200
// Keep the laser unplugged unless the clearance, eye safety and
// peak current checks in WIRING.md all pass. Pulses do not limit current.
const bool ENABLE_LASER = false;
const byte laserS = 5, middle = 6, laserMinus = 7;
const byte supply = 8, trig = 9, echo = 10, sensorMinus = 11;
const unsigned long usPerCm = 58;
const unsigned long limitUs = 30 * usPerCm;
unsigned long lastPing;
byte flashPhase;

void driveLow(byte pin) {
  digitalWrite(pin, LOW);
  pinMode(pin, OUTPUT);
}

void setup() {
  driveLow(laserS);
  pinMode(middle, INPUT);  // No internal pull-up
  driveLow(laserMinus);
  driveLow(LED_BUILTIN);
  driveLow(sensorMinus);
  driveLow(trig);
  pinMode(echo, INPUT);
  pinMode(supply, OUTPUT);
  digitalWrite(supply, HIGH);
  Serial.begin(115200);
}

void loop() {
  unsigned long now = millis();
  if (now - lastPing < 100) return;
  lastPing = now;
  digitalWrite(trig, HIGH);
  delayMicroseconds(10);
  digitalWrite(trig, LOW);
  unsigned long us = pulseIn(echo, HIGH, 25000UL);
  if (us < 2 * usPerCm || us > 400 * usPerCm) {
    digitalWrite(LED_BUILTIN, LOW);
    flashPhase = 0;
    Serial.println(F("-- cm [....................] [NO ECHO]"));
    return;
  }

  bool locked = us < limitUs;
  digitalWrite(LED_BUILTIN, locked);
  // Three brief pulses at 400 ms intervals per uninterrupted lock.
  if (!locked) {
    flashPhase = 0;
  } else if (ENABLE_LASER && flashPhase < 9) {
    if (flashPhase % 4 == 0) {
      digitalWrite(laserS, HIGH);
      delay(5);
      digitalWrite(laserS, LOW);
    }
    ++flashPhase;
  }

  unsigned int tenths = us * 10 / usPerCm;
  byte bars = map(min(us, 100 * usPerCm), 2 * usPerCm, 100 * usPerCm, 20, 1);
  Serial.print(tenths / 10);
  Serial.print('.');
  Serial.print(tenths % 10);
  Serial.print(F(" cm ["));
  for (byte i = 0; i < 20; ++i) Serial.print(i < bars ? '#' : '.');
  Serial.println(locked ? F("] [TARGET LOCK]") : F("] [CLEAR]"));
}

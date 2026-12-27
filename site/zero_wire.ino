// Uno Sentry | Arduino Uno R3 (5 V) | Serial Monitor 115200
// Laser enabled at startup. Secure the beam on a matte wall away from eyes.
// Check WIRING.md before power-up. D5 and D7 must each carry <= 20 mA.
const byte laserS = 5, middle = 6, laserMinus = 7;
const byte supply = 8, trig = 9, echo = 10, sensorMinus = 11;
const unsigned long pingMs = 80, timeoutUs = 25000, usPerCm = 58;

enum Zone { CLEAR, SOLID, BLINK, STROBE };
Zone zone = CLEAR;
bool lit = false;
unsigned long lastToggleMs;
enum PingState { IDLE, TRIGGER_HIGH, WAIT_RISE, WAIT_FALL };
PingState ping = IDLE;
unsigned long lastPingMs, triggerUs, riseUs;

void driveLow(byte pin) {
  digitalWrite(pin, LOW);
  pinMode(pin, OUTPUT);
}

void setup() {
  driveLow(laserS);
  pinMode(middle, INPUT);  // Floating, no pull-up
  driveLow(laserMinus);
  driveLow(LED_BUILTIN);
  driveLow(sensorMinus);
  driveLow(trig);
  pinMode(echo, INPUT);
  pinMode(supply, OUTPUT);
  digitalWrite(supply, HIGH);
  Serial.begin(115200);
}

void setLights(bool on) {
  lit = on;
  digitalWrite(laserS, on ? HIGH : LOW);
  digitalWrite(LED_BUILTIN, on ? HIGH : LOW);
}

void finishPing(unsigned long widthUs, unsigned long nowMs) {
  ping = IDLE;
  Zone next = CLEAR;
  if (widthUs > 0 && widthUs < 100 * usPerCm) {
    if (widthUs < 20 * usPerCm) next = STROBE;
    else if (widthUs < 50 * usPerCm) next = BLINK;
    else next = SOLID;
  }
  // Start each active zone ON. Repeated readings preserve blink phase.
  if (next != zone) {
    zone = next;
    lastToggleMs = nowMs;
    setLights(zone != CLEAR);
  }

  if (widthUs) {
    unsigned int tenths = widthUs * 10 / usPerCm;
    Serial.print(tenths / 10);
    Serial.print('.');
    Serial.print(tenths % 10);
  } else {
    Serial.print(F("--"));
  }
  Serial.print(F(" cm ["));
  byte bars = zone == CLEAR ? 0 : 20 - widthUs / (5 * usPerCm);
  for (byte i = 0; i < 20; ++i) Serial.print(i < bars ? '#' : '.');
  switch (zone) {
    case CLEAR:  Serial.println(F("] [CLEAR]")); break;
    case SOLID:  Serial.println(F("] [SOLID ON]")); break;
    case BLINK:  Serial.println(F("] [1S BLINK]")); break;
    case STROBE: Serial.println(F("] [FAST STROBE]")); break;
  }
}

void pollSensor(unsigned long nowMs) {
  if (ping == IDLE) {
    if (nowMs - lastPingMs < pingMs) return;
    lastPingMs = nowMs;
    digitalWrite(trig, HIGH);
    triggerUs = micros();
    ping = TRIGGER_HIGH;
    return;
  }

  unsigned long nowUs = micros();
  if (ping == TRIGGER_HIGH) {
    // At least 10 us, allowing for the Uno's 4 us micros() resolution.
    if (nowUs - triggerUs >= 16) {
      digitalWrite(trig, LOW);
      ping = WAIT_RISE;
    }
  } else if (nowUs - triggerUs >= timeoutUs) {
    finishPing(0, nowMs);  // Missing or stuck echo
  } else if (ping == WAIT_RISE && digitalRead(echo) == HIGH) {
    riseUs = nowUs;
    ping = WAIT_FALL;
  } else if (ping == WAIT_FALL && digitalRead(echo) == LOW) {
    finishPing(nowUs - riseUs, nowMs);
  }
}

void loop() {
  unsigned long nowMs = millis();
  pollSensor(nowMs);
  if (zone != BLINK && zone != STROBE) return;
  unsigned long halfPeriodMs = zone == BLINK ? 500 : 100;
  if (nowMs - lastToggleMs >= halfPeriodMs) {
    lastToggleMs += halfPeriodMs;
    setLights(!lit);
  }
}

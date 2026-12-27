// Uno Sentry | Arduino Uno R3 (5 V) | Serial Monitor 115200
// Laser enabled on movement. Secure the beam on a matte wall away from eyes.
// Check WIRING.md before power-up. D5 and D7 must each carry <= 20 mA.
const byte laserS = 5, middle = 6, laserMinus = 7;
const byte supply = 8, trig = 9, echo = 10, sensorMinus = 11;
const unsigned long pingMs = 80, timeoutUs = 25000, usPerCm = 58;

const unsigned long moveUs = 4 * usPerCm, nearUs = 100 * usPerCm;
const unsigned long holdMs = 20000UL;
unsigned long previousUs, lastMoveMs;

enum Zone { IDLE, SOLID, BLINK, STROBE };
Zone zone = IDLE;
bool lit = false;
unsigned long lastToggleMs;
enum PingState { PING_READY, TRIGGER_HIGH, WAIT_RISE, WAIT_FALL };
PingState ping = PING_READY;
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
  ping = PING_READY;
  // Zero means no echo. Only compare distances from two valid pings.
  unsigned long changeUs = widthUs > previousUs ? widthUs - previousUs : previousUs - widthUs;
  bool moved = previousUs && widthUs && changeUs >= moveUs;
  bool departed = previousUs && previousUs < nearUs && (!widthUs || widthUs >= nearUs);
  previousUs = widthUs;
  if (moved || departed) lastMoveMs = nowMs;

  // A lost echo acts as far away during the hold, never as zero cm.
  Zone next = IDLE;
  if (moved || departed || zone != IDLE) {
    if (!widthUs || widthUs >= 50 * usPerCm) next = SOLID;
    else if (widthUs >= 20 * usPerCm) next = BLINK;
    else next = STROBE;
  }
  // Start each active zone ON. Repeated readings preserve blink phase.
  if (next != zone) {
    zone = next;
    lastToggleMs = nowMs;
    setLights(zone != IDLE);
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
  byte bars = widthUs && widthUs < nearUs ? 20 - widthUs / (5 * usPerCm) : 0;
  for (byte i = 0; i < 20; ++i) Serial.print(i < bars ? '#' : '.');
  switch (zone) {
    case IDLE:   Serial.println(F("] [IDLE]")); break;
    case SOLID:  Serial.println(F("] [SOLID ON]")); break;
    case BLINK:  Serial.println(F("] [1S BLINK]")); break;
    case STROBE: Serial.println(F("] [FAST STROBE]")); break;
  }
}

void pollSensor(unsigned long nowMs) {
  if (ping == PING_READY) {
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
  // Expire even between pings. Unsigned subtraction tolerates millis() rollover.
  if (zone != IDLE && nowMs - lastMoveMs >= holdMs) {
    zone = IDLE;
    setLights(false);
  }
  pollSensor(nowMs);
  if (zone != BLINK && zone != STROBE) return;
  unsigned long halfPeriodMs = zone == BLINK ? 500 : 100;
  if (nowMs - lastToggleMs >= halfPeriodMs) {
    lastToggleMs += halfPeriodMs;
    setLights(!lit);
  }
}

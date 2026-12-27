// Uno R3. No Serial: D1 is the shared status LED supply.
// Matrix row anodes (9,14,8,12,1,7,2,5), column cathodes
// (13,3,4,10,6,11,15,16). One resistor per column and status LED.
const byte row[] = {4,5,6,7,8,9,10,11};
const byte col[] = {12,13,A0,A1,A2,A3,A4,A5};
const byte statusPin = 1, trig = 3, echo = 2;
volatile unsigned long rise, width;
volatile bool armed, started;
unsigned long lastPing, lastSlot;
unsigned int cm;
byte pixels[8], slot, sourcePin, sinkPin;
bool driving;

void onEcho() {
  if (!armed) return;
  unsigned long now = micros();
  if (digitalRead(echo)) {
    rise = now;
    started = true;
  } else if (started) {
    width = now - rise;
    armed = false;
  }
}

void setup() {
  pinMode(statusPin, INPUT);
  pinMode(trig, OUTPUT);
  pinMode(echo, INPUT);
  attachInterrupt(digitalPinToInterrupt(echo), onEcho, CHANGE);
}

// Each byte represents a horizontal row. Bit 0 is the left edge.
void draw(unsigned long ms) {
  const byte sight[] = {0x18,0x18,0x24,0xdb,0xdb,0x24,0x18,0x18};
  for (byte y = 0; y < 8; ++y) {
    if (!cm) pixels[y] = (y == 3 && ms % 1200 < 600) ? 0x3c : 0;
    else if (cm <= 20) pixels[y] = ms % 500 < 250 ? sight[y] : 0;
    else if (cm <= 80) {
      byte bars = map(cm, 80, 21, 1, 8);
      pixels[y] = (y & 1) ? 0 : (1U << bars) - 1;
    } else pixels[y] = 1U << ((ms / 120) % 8);
  }
}

void refresh(unsigned long now) {
  if (now - lastSlot < 135) return;
  lastSlot = now;
  if (driving) {
    digitalWrite(sourcePin, LOW);
    pinMode(sourcePin, INPUT);
    pinMode(sinkPin, INPUT);
    driving = false;
  }
  // Alternate a status slot with each group of eight pixel slots.
  byte y = slot / 9, x = slot % 9;
  slot = (slot + 1) % 72;
  if (x == 8) {
    if (!cm) return;
    sourcePin = statusPin;
    sinkPin = row[cm <= 20 ? 2 : cm <= 80 ? 1 : 0];
  } else {
    if (!(pixels[y] & (1U << x))) return;
    sourcePin = row[y];
    sinkPin = col[x];
  }
  pinMode(sinkPin, OUTPUT);
  pinMode(sourcePin, OUTPUT);
  digitalWrite(sourcePin, HIGH);
  driving = true;
}

void loop() {
  unsigned long now = micros();
  refresh(now);
  if (now - lastPing >= 70000UL) {
    lastPing = now;
    noInterrupts();
    unsigned long us = width;
    width = 0;
    started = false;
    armed = true;
    interrupts();
    cm = us >= 116 && us <= 23200 ? (us + 29) / 58 : 0;
    draw(millis());
    digitalWrite(trig, HIGH);
    delayMicroseconds(10);
    digitalWrite(trig, LOW);
  }
}

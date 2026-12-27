# Zero-wire ultrasonic + KY-008 sentry

## 1. Find the digital header

With the USB-B connector on your right and the digital header nearest you, look for the small break between 7 and 8. Read the Uno markings. Disconnect all power before changing parts. Old sketches can drive pins unexpectedly, so first flash the default sketch on the bare board if its previous program is unknown.

```text
DIGITAL      0 1 2 3 4   5   6   7   |   8    9    10    11   12 13 GND
KY-008                   S   NC  -   |                            L
Ultrasonic                           |  VCC  TRIG  ECHO  GND
```

## 2. Seat the HC-SR04

Check your sensor's documentation. The Uno R3 specifies 20 mA per GPIO. Both D8 and D11 carry the sensor current, typically about 15 mA. Use only a module whose peak demand stays within 20 mA and that tolerates the reduced GPIO supply voltage. Stop if uncertain. Never connect these pins to power rails.

| HC-SR04 | Uno | Direction |
|---|---|---|
| VCC | D8 | OUTPUT HIGH |
| TRIG | D9 | Trigger pulse ≥10 µs every 80 ms |
| ECHO | D10 | INPUT |
| GND | D11 | OUTPUT LOW |

Point the silver cans out over the edge. Align all four pins, check the printed labels and push straight down. Stop if reversed, offset or obstructed.

## 3. Seat the KY-008

**D5 is enabled by default and can stay HIGH continuously.** Check the labels with USB disconnected. The step 3 render isolates the laser to show pin order. Only seat both boards if they clear one another without bending pins or touching conductors.

| KY-008 | Uno | Function |
|---|---|---|
| S | D5 | OUTPUT in sync with the onboard L LED on D13 |
| Middle | D6 | INPUT, floating, no pull-up |
| − | D7 | OUTPUT LOW |

- **Current.** Use a 5 V module with an unused middle pin and onboard current limiting. Verify that startup and continuous current stay within 20 mA per Uno pin. D5 sources and D7 sinks the full laser current. Blinking cannot protect an overloaded pin.
- **Eyes.** Use a verified Class 1 module. Secure the beam toward a matte wall below eye level before connecting USB. Never look into the aperture or point it at people, animals, glass or reflective surfaces.

If fit, ratings or aim are uncertain, leave the KY-008 out. The onboard LED follows the same pattern without a code change. For an optional external LED, connect its long leg to D13 and its short leg through a 220 Ω resistor to adjacent GND. Keep bare leads separated.

## 4. Upload and test the movement timer

Connect USB-B to your Mac. Open `firmware/zero_wire/zero_wire.ino` in Arduino IDE, choose Arduino Uno and its USB port, then Upload. Open Serial Monitor at 115200 baud.

For the CLI, install the Arduino AVR core and replace the example port with the one from `arduino-cli board list`. Run from the repository root.

```sh
PORT=/dev/cu.usbmodemXXXX; arduino-cli compile --fqbn arduino:avr:uno --upload -p "$PORT" firmware/zero_wire && arduino-cli monitor -p "$PORT" --config baudrate=115200
```

The Uno starts in `[IDLE]`. A change of **4 cm or more** between consecutive valid readings, toward or away from the sensor, starts a **20-second hold**. Every movement resets the full 20,000 ms timer. The first reading after startup or a missing echo sets a baseline.

A target moving from under 1 m to 1 m or farther also triggers the hold, even if the change is under 4 cm. Losing the echo from a target under 1 m counts once. Repeated missing echoes do not extend the timer.

| Condition | Laser and L LED | Serial |
|---|---|---|
| Startup or 20 seconds without movement | Off | `[IDLE]` |
| Active, 50 cm or farther, or no echo | Continuously on | `[SOLID ON]` |
| Active, 20 cm to under 50 cm | 500 ms on, 500 ms off | `[1S BLINK]` |
| Active, under 20 cm | 100 ms on, 100 ms off | `[FAST STROBE]` |

### Test the timer

Keep the test target outside the beam. Start with a flat book at 75 cm and wait for `[IDLE]`. Move it to 70 cm in one quick motion. Both lights should come on. After 15 seconds, move it again to 60 cm. Both should still be on at the original 20-second mark and turn off **20 seconds after the second move**.

Next, move to 35 cm, then 15 cm. Remove the book. If the sensor loses the echo, expect solid light for another 20 seconds. Example output, with repeated lines omitted, is shown below.

```text
75.0 cm [#####...............] [IDLE]
70.0 cm [######..............] [SOLID ON]
60.0 cm [########............] [SOLID ON]
60.0 cm [########............] [IDLE]
35.0 cm [#############.......] [1S BLINK]
15.0 cm [#################...] [FAST STROBE]
-- cm [....................] [SOLID ON]
-- cm [....................] [IDLE]
```

The sensor pings every 80 ms. A 25 ms timeout prints `-- cm`. Very close, soft or angled targets can cause missed echoes. If you see repeated dashes, disconnect USB, check pin order and retry with a flat book at 75 cm.

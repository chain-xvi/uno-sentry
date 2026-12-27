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

## 4. Upload and check all three zones

Connect USB-B to your Mac. Open `firmware/zero_wire/zero_wire.ino` in Arduino IDE, choose Arduino Uno and its USB port, then Upload. Open Serial Monitor at 115200 baud.

For the CLI, install the Arduino AVR core and replace the example port with the one from `arduino-cli board list`. Run from the repository root.

```sh
PORT=/dev/cu.usbmodemXXXX; arduino-cli compile --fqbn arduino:avr:uno --upload -p "$PORT" firmware/zero_wire && arduino-cli monitor -p "$PORT" --config baudrate=115200
```

Move a flat target in front of the sensor, outside the beam. The laser and onboard L LED change together. Each blink pattern starts on and repeats until the zone changes.

| Distance | Laser and L LED | Serial |
|---|---|---|
| 100 cm or farther, or no echo | Off | `[CLEAR]` |
| 50 cm to under 100 cm | Continuously on | `[SOLID ON]` |
| 20 cm to under 50 cm | 500 ms on, 500 ms off | `[1S BLINK]` |
| Under 20 cm | 100 ms on, 100 ms off | `[FAST STROBE]` |

```text
120.0 cm [....................] [CLEAR]
75.0 cm [#####...............] [SOLID ON]
35.0 cm [#############.......] [1S BLINK]
15.0 cm [#################...] [FAST STROBE]
-- cm [....................] [CLEAR]
```

The sensor pings every 80 ms. A missing echo times out after 25 ms and switches both outputs off. Very close, soft or angled targets can cause missed echoes. If you see repeated dashes, check pin order with USB disconnected, then retry with a flat book at 75 cm.

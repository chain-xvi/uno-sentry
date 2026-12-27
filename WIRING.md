# Zero-wire ultrasonic + KY-008 sentry

## 1. Find the digital header

With the USB-B connector on your right and the digital header nearest you, look for the small break between 7 and 8. Read the Uno markings. Disconnect all power before changing parts. Old sketches can drive pins unexpectedly, so first flash the default sketch on the bare board if its previous program is unknown.

```text
DIGITAL      0 1 2 3 4   5   6   7   |   8    9    10    11   12 13 GND
Optional KY              S   NC  -   |                            L
Ultrasonic                           |  VCC  TRIG  ECHO  GND
```

## 2. Seat the HC-SR04

Check your sensor's documentation. The Uno R3 specifies 20 mA per GPIO. Both D8 and D11 carry the sensor current, typically about 15 mA. Use only a module whose peak demand stays within 20 mA and that tolerates the reduced GPIO supply voltage. Stop if uncertain. Never connect these pins to power rails.

| HC-SR04 | Uno | Direction |
|---|---|---|
| VCC | D8 | OUTPUT HIGH |
| TRIG | D9 | 10 µs output |
| ECHO | D10 | INPUT |
| GND | D11 | OUTPUT LOW |

Point the silver cans out over the edge. Align all four pins, check the printed labels and push straight down. Stop if reversed, offset or obstructed.

## 3. Choose the indicator

The built-in L LED works with no extra parts. For a non-laser external light put the long LED leg in D13. Twist its short leg securely to a 220 Ω resistor and insert the free resistor lead in adjacent GND. Separate bare leads. Leave it off if the joint is loose.

### Optional KY-008 clearance and safety checks

The alignment drawing isolates the module. D6 and the center of the sensor header are about 10.4 mm apart. A 45 mm wide HC-SR04 extends over D5–D7. Two upright circuit boards in the same plane will overlap. **Leave the laser unplugged** unless your actual parts clear each other fully without bending, tilting, forcing pins or touching conductors.

- Verify a 5 V module with internal current limiting, an unused center pin and documented peak current at or below 20 mA including startup. D5 sources and D7 sinks that full current. A 30 mA module exceeds the rating even for 5 ms. Pulse length only reduces average current.
- Use only a verified Class 1 visible module. Skip unmarked, unknown or higher-class lasers. Secure the beam toward a matte wall below eye level, away from people, pets, glass, mirrors and shiny surfaces. Never look into the aperture or aim at eyes. If the beam points up or cannot be secured, omit it.
- Complete the hand test with the laser removed. If all checks pass, set `ENABLE_LASER = true` in the sketch, upload with the laser removed, disconnect USB and align the three pins as below. Keep the beam path clear before powering up. Use a matte target outside the beam for laser tests. Never put a hand in the beam.

| KY-008 | Uno | Function |
|---|---|---|
| S | D5 | Normally LOW, optional HIGH pulses |
| Middle | D6 | INPUT, floating, no pull-up |
| − | D7 | OUTPUT LOW |

Only insert straight down if the module's markings and geometry match. Three 5 ms pulses start 400 ms apart per uninterrupted lock. Losing the echo or leaving range allows another burst. To disable, unplug USB, remove the laser and restore the default sketch.

## 4. Upload and test on Mac

Use a USB data cable. In Arduino IDE open `firmware/zero_wire/zero_wire.ino`, select Arduino Uno and the Mac USB serial port, and upload. Select Serial Monitor at 115200 baud. With the laser removed, move a hand from 40 cm to 20 cm. The bar grows as distance decreases.

```text
40.0 cm [#############.......] [CLEAR]
20.0 cm [#################...] [TARGET LOCK]
-- cm [....................] [NO ECHO]
```

A valid echo from 2 cm to under 30 cm triggers lock. From 30 through 400 cm the state is clear. Missing echoes, very close objects, fabric and angled targets can mislead ultrasound. For repeated missing echoes, disconnect USB, check pin order and retry with a flat book at 40 cm.

# Uno Sentry

[Four-step 3D guide](https://uno-sentry.chain-48a.workers.dev/) · [Wiring](WIRING.md) · [Parts](BOM.md) · [Arduino sketch](firmware/zero_wire/zero_wire.ino)

A zero-jumper proximity monitor for the 5 V Arduino Uno R3. The HC-SR04 pings every **80 ms**. The KY-008 laser and onboard L LED switch together. Serial Monitor shows distance, a 20-character bar and the current state at **115200 baud**.

**Laser enabled by default.** The beam can stay on continuously. Aim at a matte wall below eye level, away from eyes and reflective surfaces. Check the [module ratings and fit](WIRING.md) before power-up. Both D5 and D7 carry the laser current. Keep it within 20 mA per pin, including startup. If uncertain, leave the laser out and use the onboard LED.

![Uno Sentry with the KY-008 beside the Uno](site/sentry.webp)

## Three proximity zones

| Distance | Laser and L LED | Serial |
|---|---|---|
| 100 cm or farther, or no echo | Off | `[CLEAR]` |
| 50 cm to under 100 cm | Continuously on | `[SOLID ON]` |
| 20 cm to under 50 cm | 500 ms on, 500 ms off | `[1S BLINK]` |
| Under 20 cm | 100 ms on, 100 ms off | `[FAST STROBE]` |

Blinking starts on entry to a zone. Repeated readings in that zone keep the same rhythm. The sketch uses `millis()` for ping scheduling and blinking, and `micros()` to measure the echo without blocking. A 25 ms timeout prints `-- cm` with `[CLEAR]`. A missing echo does not prove the path is clear.

## Build and test

1. Place the bare Uno with USB-B on your right. Find the gap between D7 and D8. If the previous sketch is unknown, flash the bare board first. Unplug USB before fitting parts.
2. Insert the HC-SR04 with VCC, TRIG, ECHO and GND on D8, D9, D10 and D11 respectively.
3. Check clearance and aim. Insert the KY-008 with S on D5, middle on D6 (floating input) and − on D7. D5 drives the laser by default.
4. Connect USB-B to your Mac and upload. With the beam secured away from the test area, move a flat target through 120, 75, 35 and 15 cm. Expect off, solid, slow blink and fast strobe.

## Flash and monitor

Install the AVR core once with `arduino-cli core install arduino:avr`. From the repository root, replace the example port with the Uno port from `arduino-cli board list` and run this one line.

```sh
PORT=/dev/cu.usbmodemXXXX; arduino-cli compile --fqbn arduino:avr:uno --upload -p "$PORT" firmware/zero_wire && arduino-cli monitor -p "$PORT" --config baudrate=115200
```

For compile only, run `arduino-cli compile --fqbn arduino:avr:uno firmware/zero_wire`. No external libraries are required.

## Maintain the guide

Run `python3 tools/sync.py` after sketch edits. Regenerate the four illustrations and cover in Blender 4.3 with `blender -b -P tools/render.py`. Serve the Cloudflare Worker assets with `python3 -m http.server 8000 -d site`.

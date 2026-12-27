# Uno Sentry

[Four-step 3D guide](https://uno-sentry.chain-48a.workers.dev/) · [Wiring](WIRING.md) · [Parts](BOM.md) · [Arduino sketch](firmware/zero_wire/zero_wire.ino)

A zero-jumper motion detector for the 5 V Arduino Uno R3. The HC-SR04 pings every **80 ms**. The KY-008 laser and onboard L LED switch together. Serial Monitor shows distance, a 20-character bar and the current state at **115200 baud**.

**Laser enabled by default.** The beam can stay on continuously. Aim at a matte wall below eye level, away from eyes and reflective surfaces. Check the [module ratings and fit](WIRING.md) before power-up. Both D5 and D7 carry the laser current. Keep it within 20 mA per pin, including startup. If uncertain, leave the laser out and use the onboard LED.

![Uno Sentry with the KY-008 beside the Uno](site/sentry.webp)

## Movement and the 20-second hold

The Uno starts in `[IDLE]`. A change of **4 cm or more** between consecutive valid readings, toward or away from the sensor, starts a **20-second hold**. Every movement resets the full 20,000 ms timer. The first reading after startup or a missing echo sets a baseline.

A target moving from under 1 m to 1 m or farther also triggers the hold, even if the change is under 4 cm. Losing the echo from a target under 1 m counts once. Repeated missing echoes do not extend the timer.

| Condition | Laser and L LED | Serial |
|---|---|---|
| Startup or 20 seconds without movement | Off | `[IDLE]` |
| Active, 50 cm or farther, or no echo | Continuously on | `[SOLID ON]` |
| Active, 20 cm to under 50 cm | 500 ms on, 500 ms off | `[1S BLINK]` |
| Active, under 20 cm | 100 ms on, 100 ms off | `[FAST STROBE]` |

During the hold, the current distance selects the pattern. New movement in the same zone resets the timer without restarting the blink. The sketch uses `millis()` for the hold, ping schedule and blinking, and `micros()` for non-blocking echo measurement. A 25 ms timeout prints `-- cm`. The beam can stay on after a target leaves.

## Build and test

1. Place the bare Uno with USB-B on your right. Find the gap between D7 and D8. If the previous sketch is unknown, flash the bare board first. Unplug USB before fitting parts.
2. Insert the HC-SR04 with VCC, TRIG, ECHO and GND on D8, D9, D10 and D11 respectively.
3. Check clearance and aim. Insert the KY-008 with S on D5, middle on D6 (floating input) and − on D7. D5 drives the laser by default.
4. Connect USB-B to your Mac and upload. Outside the beam, start with a flat target at 75 cm and move it to 35 cm, then 15 cm. Expect a slow blink followed by a fast strobe. Hold still for 20 seconds to see `[IDLE]`, then move back to 75 cm for solid light.

## Flash and monitor

Install the AVR core once with `arduino-cli core install arduino:avr`. From the repository root, replace the example port with the Uno port from `arduino-cli board list` and run this one line.

```sh
PORT=/dev/cu.usbmodemXXXX; arduino-cli compile --fqbn arduino:avr:uno --upload -p "$PORT" firmware/zero_wire && arduino-cli monitor -p "$PORT" --config baudrate=115200
```

For compile only, run `arduino-cli compile --fqbn arduino:avr:uno firmware/zero_wire`. No external libraries are required.

## Maintain the guide

Run `python3 tools/sync.py` after sketch edits. Regenerate the four illustrations and cover in Blender 4.3 with `blender -b -P tools/render.py`. Serve the Cloudflare Worker assets with `python3 -m http.server 8000 -d site`.

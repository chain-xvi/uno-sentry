# Uno Sentry

[Open the four-step guide](https://uno-sentry.chain-48a.workers.dev/) · [Wiring and safety](WIRING.md) · [Parts](BOM.md) · [Sketch](firmware/zero_wire/zero_wire.ino)

A zero-jumper ultrasonic monitor for a 5 V Arduino Uno R3. Every 100 ms it prints distance and a 20-character bar. A valid reading below 30 cm lights the onboard L LED and prints `[TARGET LOCK]`. At 30 cm or above it prints `[CLEAR]`. A missing or out-of-range echo turns the indicator off and prints `[NO ECHO]`. This is a desk experiment. Never rely on it for protection.

![Uno Sentry with the optional KY-008 set aside](site/sentry.webp)

1. Identify D5–D7 and D8–D11 with the USB-B socket on your right. If the board has an old or unknown sketch, upload the default sketch to the bare board first. Unplug USB.
2. Check the [electrical limits](WIRING.md) and insert a compatible HC-SR04 into D8–D11.
3. Use the onboard LED by default. The optional KY-008 alignment is shown separately because standard upright modules can collide. Leave it out unless **all** checks in [WIRING.md](WIRING.md) pass. Short pulses cannot make an overcurrent module safe.
4. Connect USB-B to your Mac. Open the sketch in Arduino IDE, choose Arduino Uno and the USB port, upload, then open Serial Monitor at 115200 baud. With the laser removed, wave a hand at 15–25 cm.

## Reproduce

```sh
arduino-cli core update-index
arduino-cli core install arduino:avr
arduino-cli compile --fqbn arduino:avr:uno firmware/zero_wire
arduino-cli board list
# Replace PORT with the Mac port listed above.
arduino-cli upload --fqbn arduino:avr:uno -p PORT firmware/zero_wire
arduino-cli monitor -p PORT --config baudrate=115200
```

No external libraries. Run `python3 tools/sync.py` after sketch edits. Regenerate the four illustrations and cover with Blender 4.3 using `blender -b -P tools/render.py`. Serve the Cloudflare Worker assets with `python3 -m http.server 8000 -d site`.

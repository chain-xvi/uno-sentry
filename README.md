# Uno Sentry

Turn a Miuzei Uno R3 kit into a USB-powered proximity monitor for **€0.00 extra**. An HC-SR04 measures echo time. “Threat” means distance alone. This is a desk experiment, unsuitable for safety or security decisions.

[Interactive 3D build guide](https://uno-sentry.chain-48a.workers.dev/) · [Pin maps](WIRING.md) · [Parts](BOM.md)

![Uno Sentry in tracking mode](site/sentry.webp)

## Start tonight

1. Choose **one** sketch. Open [zero_wire.ino](firmware/zero_wire/zero_wire.ino) for no jumpers or [matrix_sentry.ino](firmware/matrix_sentry/matrix_sentry.ino) for the breadboard build.
2. With the Uno bare, connect USB, choose Arduino Uno and its port in Arduino IDE, then Upload. No extra libraries are needed. Unplug USB before wiring or changing modes.
3. Follow [WIRING.md](WIRING.md). Check polarity before reconnecting. In Zero-Wire mode use Serial Monitor at 115200 baud. Matrix mode uses D1 for lights, so close Serial Monitor.
4. Move a flat book from 100 to 50 to 15 cm straight in front of the sensor. Expect green sweep, yellow bars, then red with a blinking sight. Zero-Wire prints the same levels and speeds up the blink.

| Distance | Level | Example |
|---|---|---|
| 81–400 cm | CLEAR | Sweep |
| 21–80 cm | TRACK | More bars as distance falls |
| 2–20 cm | ALERT | Flashing crosshair |
| No valid echo | Unknown | Pulsing dash, lights off, or NO READING on Serial |

Soft fabric, angled surfaces and objects inside the blind zone can give misleading readings. A missing echo does not establish that the area is clear.

## Build and maintain

With arduino-cli installed, run from the repository root.

```sh
arduino-cli core update-index
arduino-cli core install arduino:avr
arduino-cli compile --fqbn arduino:avr:uno firmware/zero_wire
arduino-cli compile --fqbn arduino:avr:uno firmware/matrix_sentry
arduino-cli board list
# Replace PORT with the listed Uno port. Substitute the other folder for matrix mode.
arduino-cli upload -p PORT --fqbn arduino:avr:uno firmware/zero_wire
```

Serve the static Cloudflare Workers asset directory locally with `python3 -m http.server 8000 -d site`. After firmware changes run `python3 tools/sync.py`. Regenerate the images with Blender 4.3 using `blender -b -P tools/render.py`. Set STEPS=3,4 to render a subset. The last stage also produces the cover.

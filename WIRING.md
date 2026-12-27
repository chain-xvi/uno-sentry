# Wiring Uno Sentry

Flash the chosen sketch on the bare **5 V Uno R3**. Disconnect USB before assembly. Remove all previous wiring when switching sketches. Use only one mode at a time. The renders show placement and approximate lead routes. Follow the electrical connections here, regardless of jumper color.

## Zero-Wire Quickstart

Read the module labels. Point the two cans outward over the digital header edge. If the pins do not line up exactly as below, stop. Never reverse the module to make it fit.

| Uno socket | Module or lead | Role |
|---|---|---|
| D8 | VCC | Software HIGH |
| D9 | TRIG | 10 µs output pulse |
| D10 | ECHO | Input |
| D11 | GND | Software LOW |
| D13 | Optional LED long leg | Also drives onboard L |
| Adjacent GND | Resistor free end | Return for optional LED |

```text
HC-SR04    VCC  TRIG  ECHO  GND
            |     |     |    |
Uno         8     9    10   11   12   13   GND
                                      |     |
                                      +->|--R
```

For zero jumpers, tightly twist the short LED leg (flat side) to one resistor lead. Put the long leg in D13 and the free resistor lead in GND. Keep bare leads separated. R is 220 Ω or 330 Ω. If the joint is loose, skip the external LED.

The sensor typically draws about 15 mA. Each power GPIO carries that current. The Uno specifies 20 mA per I/O. Clone startup peaks and GPIO voltage drop vary, so this shortcut is conditional. Use only a known low-current module. If readings are erratic or current is uncertain, use the full build with regulated 5V and GND instead. Never tie D8 or D11 to power rails.

Reconnect USB and open Serial Monitor at 115200 baud. The L LED may flash during boot. Expect lines like `50 cm [#############.......] TRACK`.

## Full Matrix Mode

Use male-to-male jumpers. Each numbered breadboard strip connects a–e together and f–j separately. The center trench isolates the halves. Use separate strips for distinct signals. Leave the long power rails unused. If the matrix body covers holes, seat jumpers first or raise it just enough for clearance while keeping good pin contact.

| Uno | HC-SR04 |
|---|---|
| 5V | VCC |
| D3 | TRIG |
| D2 | ECHO |
| GND | GND |

### Orient and test the matrix

View the dots from the front with the printed side at the bottom, pin 1 lower left. Check the package mark or datasheet. The expected 1088AS has positive rows and negative columns.

```text
             16 15 14 13 12 11 10  9
              +-------------------+
     row 1    | * . . . . . . . |  top left
              |        ...        |
     row 8    | . . . . . . . * |  bottom right
              +------1088AS-------+
              1  2  3  4  5  6  7  8
```

Before connecting GPIOs, test the isolated display. With USB off, wire 5V through 330 Ω (or 220 Ω) to pin 9 and GND to pin 13. Apply USB briefly. Only the top-left dot should light. Power off between changes. Repeat with positive pin 5 and negative pin 16 for bottom right. Remove test leads. If either fails, check orientation and the exact part datasheet before continuing. Never test without a resistor.

| Index | Row from top (+) | Uno direct | Column from left (−) | Uno via individual R |
|---|---|---|---|---|
| 1 | 9 | D4 | 13 | D12 |
| 2 | 14 | D5 | 3 | D13 |
| 3 | 8 | D6 | 4 | A0 |
| 4 | 12 | D7 | 10 | A1 |
| 5 | 1 | D8 | 6 | A2 |
| 6 | 7 | D9 | 11 | A3 |
| 7 | 2 | D10 | 15 | A4 |
| 8 | 5 | D11 | 16 | A5 |

A0–A5 act as digital pins. Use eight resistors across the trench on unused numbered strips. Connect one end of each to its column and the other to the indicated Uno socket.

```text
D4..D11 ---- row anodes ->| column cathodes ---- R each ---- D12,D13,A0..A5
                         matrix
5V -------- VCC      D3 ---- TRIG
GND ------- GND      D2 ---- ECHO

D1 (TX) ----+-- R -- long (+) GREEN  short (-) -- row 1 / D4
            +-- R -- long (+) YELLOW short (-) -- row 2 / D5
            +-- R -- long (+) RED    short (-) -- row 3 / D6
```

| Light | Long leg via separate R | Short leg joins |
|---|---|---|
| Green | D1 | D4 / matrix pin 9 |
| Yellow | D1 | D5 / matrix pin 14 |
| Red | D1 | D6 / matrix pin 8 |

Fan D1 out from a single five-hole strip. Branch each short lead from its existing row strip. Never force multiple wires into an Uno socket. Each R is 220 Ω (red-red-brown) or 330 Ω (orange-orange-brown). Prefer 330 Ω when available.

The firmware scans one dot or status LED at a time, floating unused lines. With 5 V and a 1.8 V LED, peak current is about 14.5 mA at 220 Ω or 9.7 mA at 330 Ω. Lighting a whole row at once could overload a GPIO. Expect modest brightness indoors. D0 stays free. D1 is shared with the USB serial interface, so flash with the wiring removed. D13 may flicker the onboard L LED during scanning.

Reconnect USB after checking for shorts. A flashing dash means no valid echo. Check the sensor pin order and use a flat target. For a mirrored or scrambled pattern, repeat the corner test and check each pin against the table.

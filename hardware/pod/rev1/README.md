# CYE Robot Base, board "EPD REV 1"

This board is the first communication pod for the Probotics Cye robot. It links a PC to the robot by radio. The board has pads for two charging contacts, but the original that we examined (serial number 6) has none. Thus, we think it was for communication only. In December 2026, we made these files from photographs of it.

**Status:** The drawing agrees with the photographs, the circuit passes a simulation, and meter checks confirm the main hidden connections. We did not power the original. Nobody has made a board from these files.

> **WARNING:** The power input connects directly to the "TO ROBOT +" plate. We see no fuse or switch. When the adapter is connected, do not let metal touch both plates.

| File | Contents |
|---|---|
| `bom.csv`, `netlist.csv` | Parts, how we identified each one, and all connections |
| `sim/` | Simulation (`simulate.sh`) |
| `gerber/` | Manufacturing files |
| `kicad/` | KiCad 9 board and scripts (`build.sh` uses Docker) |
| `board-*.png` | Rendered views of the board |

## Identification

- **Markings:** Probotics, Inc. CYE Robot Base; EPD REV 1. Chip date codes are 1998.
- **Label:** FCC ID N4O-CYE1, serial number 6 (handwritten). The ID has the letter O, although it looks like "N40". The rev 2 pod shares this ID.
- **FCC filing:** [N4O-CYE1](https://fccid.io/N4O-CYE1), granted 24 February 1999, shows rev 0.1 of this board. The rev 2 board is later (probably October 1999).
- **Related filing:** [N4O-CYE2](https://fccid.io/N4O-CYE2), for the robot, has a robot board block diagram and the same rev 0.1 schematic.

EPD (Electronic Prototype Development) drew the schematic, "Cycle Time CYE Robot Base Unit", dated 24 August 1998. We compared it with rev 1:

- **Same:** serial connector, filters, all U1 pins, DTR control of the transmitter, radio module ground pins, 5 V regulator pins and charging contacts.
- **Changed:** Rev 1 removes the 51 ohm resistor before the regulator. It replaces the single 13k resistor to the transmitter with a 13k/20k divider and buffer U2.
- **Hidden on rev 1:** In the schematic, the receiver power-down pin (J4 pin 13) connects to 5 V. A meter check confirms this connection on rev 1.

## Differences from the rev 2 pod

| Item | Rev 1 | [Rev 2](../rev2/README.md) |
|---|---|---|
| Transmitter control | The PC, with DTR | Automatic, from the transmit data |
| Receiver | Always on | Off during transmission |
| Antennas | Two wires, one for each radio | One, with an antenna switch |
| Cables | Soldered to the board | Jacks |
| Charging contacts | Pads only, no contacts installed | No |

Both use 903.37 MHz in both directions, so only one side can transmit at a time.

## Transmitter control

DTR goes through FIL3 and U1 to the transmitter power-down pin (J1 pin 7). U1 inverts the signal, so the transmitter is on when DTR is clear (negative voltage). This agrees with `INVERTDTR=ON` in [a 2002 forum message](../../../docs/personalrobots.com/forum/radio-link-not-working.txt) about an older Cye. The message also gives `BAUDRATE=9600`, `DTRENABLE=ON`, `DTRONDELAY=3` and `DTROFFDELAY=10`. The person who tried these settings still had a problem. We did not test the settings.

## Accuracy

- **Measured:** height 50.8 mm, thickness 1.6 mm and holes 3.3 mm.
- **Scaled from the photos:** length 166.5 mm, arch 30.1 x 13.3 mm, and the plate hole spacing. The 0.1 in module pins give the scale. The original measures near these sizes.
- **Plate holes:** The spacing is 16.7 mm ("-" plate) and 16.4 mm ("+" plate). We do not know why they differ.
- **KiCad checks:** There are no unconnected nets or copper clearance errors. Two solder mask reports come from the "-" plate, which has a bare back on the original.
- **Hidden traces:** `build_board.py` marks them `INFERRED`. They are under U1, C3, the filters and the radio modules. Meter checks confirm the main connections, not the exact paths.
- **Known differences:** Unlike the original, the files have a small copper gap around unplated holes, and ground vias without thermal spokes.

## Meter checks

With the power disconnected, all results on the original agree with the drawing.

| From | Connected to |
|---|---|
| U1 pin 9 | J1 pin 7, but **not** J4 pin 13 |
| U1 pin 16 | J4 pins 13 and 16, J1 pin 8 |
| U1 pin 11 | J4 pin 18 |
| U2 pin 4 | J1 pin 10 |
| P1 +15V | J2 plated hole |

## Circuit simulation

`sim/simulate.sh` runs an ngspice simulation in about 30 seconds. It uses the saved KiCad board and simple chip and radio models from datasheets.

- **Normal operation:** All checks pass at 9600 and 19200 baud, and at 9 V or 16.5 V input.
- **5 V supply:** The load is about 49 mA (regulator limit 100 mA). At 16.5 V input, the regulator releases about 0.6 W and can become hot.
- **Echo:** Because the receiver is always on, the simulated PC receives a copy of each message that it sends.
- **DTR not connected:** The transmitter stays on, as it does when the PC holds DTR off.
- **Wiring faults:** The simulation found all 11 deliberate faults.

The simulation does not include the real chips and modules, their start-up times, radio range, interference or heat.

## Power adapter

A CUI Stack DPD090020-P1 (9 V DC, 200 mA, center positive) is soldered to this pod. This adapter type gives a higher voltage with a small load. We did not measure it.

The rev 0.1 FCC photo shows a larger adapter. Its label is not clear, but it seems to say 24 W input and about 15 V, 1 A output. That unit has charging contacts, so it must also supply the robot. The N4O-CYE2 diagram gives 15 V at the "+" contact. With no contacts, this pod needs only a small adapter.

The "+15V" board marking agrees with the robot voltage and probably comes from the earlier design. The Probotics FAQ also lists [the charging unit and the radio pod](../../../docs/personalrobots.com/faq/01-general.txt) as separate items.

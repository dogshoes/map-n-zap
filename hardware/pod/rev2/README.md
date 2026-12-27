# CYE Radio Pod, board "EPD REV 2"

The radio pod connects the serial port of a PC to a Probotics Cye robot through a 903 MHz radio link. We reconstructed these files in December 2026 from photographs and continuity checks of one original pod.

**Status:** The circuit passes a simulation, and meter checks confirm the main hidden connections. We did not apply power to the original pod. Nobody has made a board from these files. Read [Before ordering a board](#before-ordering-a-board) before you order one.

| File | Contents |
|---|---|
| `bom.csv` | Parts, and how we identified each one |
| `netlist.csv` | Every net and its pins |
| `sim/` | Circuit simulation. Run `simulate.sh`. |
| `gerber/` | Copper, mask, paste, silkscreen, outline and drill files |
| `kicad/` | KiCad 9 board, its generator (`build_board.py`) and `build.sh`, which rebuilds everything in Docker |
| `board-*.png` | Rendered views of the reconstructed board |

## Before ordering a board

> **WARNING:** The pod has no reverse-polarity protection. Before you connect a power adapter, measure its plug. The center must be positive.

- **Radio modules (J1, J4):** They are obsolete. In December 2026, we found no stock of the HP-II versions, only brokers who take quote requests.
  - The likeliest substitutes are HP-3 modules in the pinned "PP" package.
  - Check the full pinout. Make sure that the receiver output can drive U1.
  - Do not use first-generation HP receivers. They probably restart too slowly.
- **Antenna switch (U3):** It is obsolete, but sellers advertise leftover stock. **Do not use a standard SOT-23-6 footprint.** NEC numbers this package in the opposite direction.
- **Serial jack (P1):** The contacts match a standard 4-contact handset (RJ9) footprint, but the posts are about 1.5 mm off. Test the fit of the jack.
- **Newer part numbers:** Use MAX232CWE+ for U1, LMV321M5X/NOPB for U2 and onsemi 74AC14 in SO-14 for U4.
- **FIL1, FIL2:** These are probably Laird 28F0121-0SR ferrite beads. The schematic of the earlier rev 0.1 board gives this part number.
- **Optional improvement:** Add 0.1 uF across the receiver supply, J4 pins 15 and 16.

## Identification

| Item | Value |
|---|---|
| Board markings | Probotics, Inc. CYE Radio Pod Board; EPD REV 2; VPC-2 94V-0; 42-99 (probably week 42 of 1999) |
| FCC ID | **N4O-CYE1**, with the letter O. It can look like N40, but the FCC has no N40 grantee. |
| FCC filing | [N4O-CYE1](https://fccid.io/N4O-CYE1), Probotics Inc., Pittsburgh, granted 24 February 1999. Class B computing device peripheral, "Contains a 903.43 MHz transmitter" |
| Related filing | [N4O-CYE2](https://fccid.io/N4O-CYE2), 25 November 1998, for the robot. Part 15 low power transceiver, 903.43 MHz |
| Radio frequency | 903.37 MHz, from the channel pins, the Linx datasheets and the Probotics FAQ. The FCC filings say 903.43 MHz. Linx gives an accuracy of ±50 kHz, so most of the 60 kHz difference can be normal tolerance. |

Both filings list schematics, internal photos, a manual and test reports. The CYE1 schematic and photos show the earlier rev 0.1 board, not this pod. See the [rev 1 pod](../rev1/README.md). We did **not** read the other documents.

## How it works

The pod passes bytes through. It has no processor that handles messages.

- **Serial:** Transmit data goes from P1 through FIL2 and U1 (MAX232). Receive data goes through U1 and FIL1 to P1. Only transmit, receive and ground have wires. There is no DTR.
- **Transmit data:** R1 and R2 divide the 5 V signal to 3 V, and U2 sends it to the transmitter. The Linx datasheet gives this circuit for rates above 9600 baud.
- **Transmit/receive control:** A low on the transmit data line discharges C14 through D1. U4 then turns on the transmitter, turns off the receiver and moves the antenna switch (U3). After the data stops, C14 charges through R3, and the pod returns to receive mode. The pod also stays in receive mode if the serial cable is idle or unplugged.
- **Channel:** All channel-select pins on both modules connect to ground, which selects 903.37 MHz. Probotics gives the same frequency in [the forum archive](../../../docs/personalrobots.com/forum/radio-frequency.txt).
- **Power:** A center-positive jack feeds a 78L05, which makes 5 V.

### Power adapter

The adapter is a CUI Stack DPD090020-P5 (model DV-9200): 120 V 60 Hz input, unregulated 9 V DC 200 mA output. The datasheet for a [later version](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/1060/DPD090020-P5P-SZ.pdf) gives a 2.1 x 5.5 mm plug and up to 16.5 V with no load. The 78L05 accepts this voltage.

CUI also sold a center-negative version (P5N), and the label does not say which version this is. **Measure the plug before you connect it.**

## Accuracy

The scale comes from the 0.1 in module pins. Known pins fit to about 0.002 in.

- **Board:** 118 x 74 mm, 1.6 mm thick. A ruler on the original read 118.2 x 73.7 mm.
- **Mounting holes:** 3.5 mm in diameter and 44.45 mm (1.75 in) apart along the long sides and 63.5 mm (2.5 in) apart across the board. The original measures 44.5 mm and 63.5 mm.
- **Lettering:** The text has the same words, position, size and direction as the original. The letter shapes differ slightly. The "TEST" ink stamp and the marks of the original board maker are not included, and some part outlines are simplified.
- **Pads:** The photos do not show the pads under the two-pad parts. We set their length to fit standard parts.
- **KiCad checks:** There are no unconnected nets or copper clearance errors. One via has no connection on the front, the same as on the original.

Parts and connectors hide some traces in every photo. We inferred the paths of these traces, and `build_board.py` marks them `INFERRED`. The meter checks confirm their connections, except U1 pin 12 and the 5 V feed.

## Meter checks

Do these checks with the power off. You do not have to remove parts.

| Check | Expected | Original board |
|---|---|---|
| P1 pin 1 to FIL1 | connected | confirmed |
| P1 pin 2 to FIL2 | connected | confirmed |
| J4 pin 18 to U1 pin 11 | connected | confirmed |
| U4 pin 2 to U4 pin 13 and J1 pin 7 | connected | confirmed |
| U4 pin 12 to J4 pin 13 | connected | confirmed |
| U4 pin 2 to U4 pin 12 | **not** connected | confirmed |
| U1 pin 12 to R1, D1 and R3 | connected | not checked |
| J4 pin 16 and J1 pin 8 to 5 V | connected | not checked |
| Via beside R3 to R3 | **not** connected | not checked |

### Serial connector (P1)

Pin 1 has the square pad. From behind the connector, with the component side up, the pins read 4, 3, 2, 1 from left to right.

| P1 pin | Signal | Cable color (expected) | DB-9 pin |
|---|---|---|---|
| 1 | pod to PC, through FIL1 | yellow | 2 |
| 2 | PC to pod, through FIL2 | green | 3 |
| 3 | not connected | | |
| 4 | ground | black | 5 |

The colors and DB-9 pins come from [the DB-9 thread](../../../docs/personalrobots.com/forum/cye-db-9-connector.txt), which is about an older Cye. Compare them with the real cable.

## Design checks

The pin numbers, polarity and voltage levels agree with the datasheets.

| Area | Result |
|---|---|
| 5 V supply | About 40 to 50 mA, with simulated peaks of 66 mA. The limit is 100 mA. An input of 9 to 16.5 V is in range. |
| MAX232 | The capacitors, polarity and unused pins are correct. C5 can return to 5 V. |
| Transmit data | R1 and R2 give 3.03 V, as Linx recommends. U2 is fast enough (3 us in a 52 us bit). |
| Receive data | The 3 V output is above the 2.0 V input threshold of the MAX232. |
| Antenna switch | The logic is correct. The 5 V control is within the 5.3 V limit. |
| Antenna traces | About 78 ohm, not 50 ohm. The traces are short, so they lose only about 0.2 dB. |

The original design has two more weak points:

- The nearest bulk capacitor to the receiver supply pin is C3, about 4 in away along the trace. Linx recommends low-ESR capacitors on this line.
- The regulator tab has very little copper to remove heat.

### Timing conflict

The pod turns off the receiver for every message. The server program waits only 100 ms for a reply.

| Linx receiver | Restart time | Minimum off time | Fits 100 ms |
|---|---|---|---|
| First-generation HP | up to 95 ms | 300 ms | no |
| [HP-3](https://media.digikey.com/pdf/Data%20Sheets/Linx%20Technologies%20PDFs/linxovrvw.pdf) | 3 ms | not given | yes |

We did not find the HP-II datasheet, and we do not know which generation the original modules are. The pod was a working product with this wiring. Thus, its receiver probably restarts faster than the first-generation figures.

### Unmarked capacitors

We did **not** measure these capacitors. Their body colors make three groups that match the circuit. A color shows that parts are probably the same type, but it does not show their value.

| Parts | Body | Probable value | Basis |
|---|---|---|---|
| C1, C4, C14, C15 | tan | 0.1 uF | Usual decoupling value. C14 also fits the timing below. |
| C9, C10 | brown | 1000 pF | NEC test circuit, same position |
| C11, C12, C13 | pink | 51 pF | NEC test circuit, same position |

C14 must keep the transmitter on through the nine high bits of an `FF` byte. At 19200 baud, this time is 0.47 ms. It needs at least 23 nF with a typical 74AC14, and 71 nF in the worst case. At 9600 baud, these limits double, and 0.1 uF is not sufficient in the worst case.

## Circuit simulation

`sim/simulate.sh` runs an ngspice simulation in about a minute. It uses the pins and nets from the saved KiCad board. The chips and radio modules are simplified models from datasheet figures.

With C14 at 0.1 uF, every check passes at 9 V and at 16.5 V input. The pod starts to transmit 22 us after the first low bit. It returns to receive mode 1.5 ms after the message ends (0.2 to 2.5 ms for the full 74AC14 range).

- **C14:** 10 nF fails. 22 nF and 47 nF pass for only some 74AC14 chips. 0.1 uF passes for all. With 0.22 uF, the chip with the lowest threshold is later than the 0.1 ms limit in the test.
- **Power-up:** The transmitter is on for about 2 ms while C14 charges.
- **Antenna path:** The loss is about 0.7 dB with the switch and capacitors included. Coupling capacitors from 10 pF to 1000 pF make little difference.

The simulation found 10 of 11 deliberate wiring faults. It did not find C5 connected to ground, because the circuit also operates that way. Thus, a pass does not prove that the wiring is the same as the original.

The simulation does not include the real chips and modules, their start-up times, radio range, interference, heat or mechanical fit.

## Software simulation of a pod

The server program (`RRRSrv`) does not connect to a pod alone. The simulator must also answer as the robot. There are two ways to connect it:

1. **Virtual serial port (recommended).** This tests the real port code. You can replace it with a real pod later.
2. **`RegisterSimClient`.** This automation call sends messages to a window instead of the serial port. It needs a Windows program, and it does not include serial timing.

Use these settings in the `[GENERAL]` section of the `cyesrv` INI file:

```ini
BAUDRATE=19200
ENCODE=1
FULLDUPLEX=OFF
DTRENABLE=OFF
```

The program defaults are 4800 baud, `ENCODE=0` and `FULLDUPLEX=ON`. If `ENCODE=1`, the program queues commands only when `FULLDUPLEX=OFF`.

The simulated pod must have this behavior:

| Behavior | Value | Source |
|---|---|---|
| Byte time | 0.52 ms | 19200 baud, 8N1 |
| Direction | one way at a time, no echo | The receiver is off during transmission. |
| Loss at the start of a message | 7 ms typical, 15 ms maximum | transmitter start-up, Linx datasheet |
| More time for the receiver to settle | up to 10 ms | Linx datasheet |
| Return to receive mode | about 1.5 ms after the message, **if** C14 is 0.1 uF | circuit simulation |
| Receiver restart | not known | See [Timing conflict](#timing-conflict). |
| No signal | line held low (a break), with stray bytes from noise | Linx datasheet, forum |

The simulated robot must do these tasks as a minimum:

- Decode the message frames and check the CRC.
- Answer `ISTRT` (11) with `ASTRT` (12), and answer polls (10).
- Acknowledge message numbers.
- Send `Q` status messages.
- Reply in less than 100 ms.

### Open question: the start of each message

A poll is about 10 bytes, or 5.2 ms. The transmitter needs about 7 ms to start, so a full poll could end before the radio is ready. Either these modules start faster, or the original INI file added more lead-in bytes.

`PRE_FLAG` sets the number of lead-in bytes. The default is 2, and the maximum is 1000. At 19200 baud, a start-up time of 7 to 15 ms needs about 14 to 29 lead-in bytes.

One of these sources could answer the question:

- an original rev 2 `cyesrv.ini` file
- a scope on U4 pin 2 and J1 pin 6 (clear to send)
- the FCC test reports

Until then, make this delay adjustable in the simulator, with a default of zero.

## Sources

- FCC filings and the Linx HP-3 overview: see the links above
- Linx [transmitter](https://hallaweb.jlab.org/tech/Detectors/public_html/manuals/data_sheets-manuals/J-L/L/linx_technologies/HPTRANS.PDF) and [receiver](https://hallaweb.jlab.org/tech/Detectors/public_html/manuals/data_sheets-manuals/J-L/L/linx_technologies/HPRECEIV.PDF) datasheets
- [Probotics FAQ](../../../docs/personalrobots.com/faq/01-general.txt)
- TI [MAX232](https://www.ti.com/lit/ds/symlink/max232.pdf) and [74AC14](https://www.ti.com/lit/ds/symlink/sn74ac14.pdf), ST [L78L](https://www.st.com/resource/en/datasheet/l78l.pdf) datasheets
- NEC [uPG152TA](https://qsl.net/n9zia/wireless/pdf/u152ta.pdf), TI [LMV321-N](https://www.ti.com/lit/ds/symlink/lmv321-n.pdf), ST [78L05 marking thread](https://community.st.com/t5/power-management/marking-code-of-quot-l78l05abutr-quot/td-p/167610)

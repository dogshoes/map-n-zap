# Cye SR robot board, "EPD REV 4"

This is the main board of a Probotics Cye SR robot. We reconstructed these files in December 2026 from photographs of one original board.

**Status:** This is a first version. The parts are mostly read from the board. About half of the nets have at least one hidden link, which we worked out from the circuit. Meter checks have started, and some disagree with the netlist (see [Not known](#not-known)). Nobody has applied power to the board, or made a board from these files. **Do not order a board from these files yet.** Do the [meter checks](#meter-checks) first.

| File | Contents |
|---|---|
| `bom.csv` | Parts, and how we identified each one |
| `netlist.csv` | Every net, its pins, and how sure we are |
| `kicad/` | KiCad 9 board, its generator (`build_board.py`), its data (`parts.csv`, `copper.csv`) and `build.sh`, which rebuilds everything in Docker |
| `gerber/` | Copper, mask, paste, silkscreen, outline and drill files |
| `board-*.png` | Rendered views of the reconstructed board |
| `firmware-dump.md` | How to read the firmware chip. Nobody has done this yet. |
| `encoder-disc/` | Drawing of the encoder disc |

> **WARNING:** Remove the thin strand between J1 pins 8 and 9 before you apply power. The owner measured 4.5 kohm there, so it is not a short circuit, but it joins the radio supply to ground.

## How it works

"Inferred" shows a link that we did not see.

- **Power:** The relay K1 connects the battery to the board. FU1 protects the +12V supply. VR1 makes 5 V. VR2 makes the supply for the radios and the sensor LEDs, probably 8 V.
- **Watchdog:** The processor must keep toggling port P2.6. U2, C16, D4, D5, C17, R22 and U7 keep the relay on only while the pulses continue. If the program stops, the robot disconnects its battery (partly inferred). C17 and R22 give a time of about 0.1 s.
- **Charger:** Power from the charging contacts goes through D8 to VR3, which looks like an LM317. The processor can select two voltages through Q5, about 14.8 V and 13.8 V (calculated, not measured). It also measures the charging input and +12V.
- **Motors:** U8 drives both motors. Each motor has one enable signal and one direction signal. The processor measures the current of each motor through R11 and R14.
- **Encoders:** Each motor has two optical sensors. U11 cleans the four signals and sends them to the processor.
- **Radio:** The circuit is almost the same as in the [rev 2 pod](../../pod/rev2/README.md). U2 mixes the data from the processor with the data from J2. The receiver turns off while the transmitter is on.
- **Memory:** U4 holds the low address byte. U3 selects the EPROM (U6) for all program reads and for data below 8000 hex. It selects the RAM (U5) for data from 8000 to FFFF hex (inferred in part).
- **Sound:** U12 drives the buzzer from both sides. R31 feeds the microphone from 5 V. C24 passes its sound, through R32 and R33, to U13, which amplifies it. A diode detector (D11, C32, R34) holds the peak of a loud sound, such as a clap, for about 0.1 s so that the processor can read it.

### Processor pins

| Function | U1 pin | Port | Status |
|---|---|---|---|
| Left motor direction, enable | 19, 28 | P1.0, HSO.0 | 19 read, 28 inferred |
| Right motor direction, enable | 20, 29 | P1.1, HSO.1 | inferred |
| Left, right motor current | 6, 5 | P0.0, P0.1 | read |
| Right encoder | 24, 25 | HSI.0, HSI.1 | read |
| Left encoder | 15, 26 | EXTINT, HSI.2 | read |
| Charging voltage, +12V voltage | 10, 11 | P0.5, P0.4 | read |
| Charge voltage select | 35 | HSO.3 | read |
| Relay watchdog | 33 | P2.6 | read |
| Radio data out, in | 18, 17 | P2.0, P2.1 | read |
| Transmitter on | 31 | P1.6 | read |
| J2 output, input | 38, 9 | P2.7, P0.7 | 38 read, 9 inferred |
| J2 input pull-up | 21 | P1.2 | read |
| LED1 | 32 | P1.7 | inferred |
| Buzzer | 27 | HSO.5 | inferred |
| Sound: amplifier output, held peak | 7, 8 | P0.2, P0.6 | read |
| Sound: amplifier output through R36 | 4 | P0.3 | read |
| PWM to timer 2 clock | 39 to 44 | P2.5 to P2.3 | read |

## Accuracy

- **Board:** 86.6 mm deep and 1.6 mm thick, measured with a ruler. The width, about 227 mm without the motor tabs, comes from the photos.
- **Back copper:** Every link follows a track in the photos. Track widths and the edges of the ground areas are simplified.
- **Motor tabs:** Each tab at the board ends is 3 mm by 19 mm, measured. Its position comes from the photos.
- **Mounting holes and motor slots:** The two corner holes are 3 mm in diameter, and the motor slots are about 3 mm long, measured on the board. The slot width, 0.8 mm, is an estimate.
- **Vias:** The positions come from the photos.
- **Front copper:** Most front tracks are **not** copies of the original paths. A router drew them as short, straight tracks that are easy to follow, between the same pins and vias. We drew a few long tracks by hand from the photos. `copper.csv` tells where each track comes from: "back photo", "front photo", "part hidden" (drawn by hand, partly under a part), or "path is ours".
- **Pads:** The photos do not show the pads under small parts. We set their size to fit standard parts. Other hole and via sizes are estimates.
- **Sensors:** The pin order of OP1 to OP4 comes from the circuit, not from a datasheet.
- **Our names:** VR3, R45, Q4, OP3 and OP4 have hidden labels. We chose these names from the gaps in the numbers.
- **Lettering:** The original board maker's marks are not included.

### KiCad checks

There are no unconnected pads, short circuits, or copper clearance errors, with a 0.13 mm limit. This shows that the board agrees with `netlist.csv`. It does not show that the netlist is the same as the original.

The report (`kicad/drc.rpt`) still has these warnings:

- Silkscreen that touches pads or other text, and footprints that are not in a KiCad library. These do not change the circuit.
- Vias with a track on only one side. Five are the unknown ends below. The others are on power, ground and charge select nets, where our front track takes a different path.

## Not known

- **Three tracks under U1:** Two tracks have both ends under U1 (`HID_240`, `HID_254`). One end of `HSO2` is also hidden.
- **Sound circuit:** The amplifier and the peak detector are confirmed by meter, except the link to the microphone itself. R36 and D12 go to U1 pin 4. C31 connects only to D12 and ground, so it probably has another link that we have not found.
- **Buzzer:** We do not know which of R27 and R29 gets the inverted signal. The buzzer operates the same way in both cases.
- **Capacitors:** Most of the small tan capacitors have no marking, and nobody has measured them.

## Meter checks

Do these checks with the battery disconnected and the power off. You do not have to remove parts. Touch the pins, not the vias.

| Check | Expected | Original board |
|---|---|---|
| J1 pin 8 to J1 pin 9 | 4.5 kohm with the strand | confirmed |
| U8 pin 3 to U1 pin 28 | connected | not checked |
| U8 pin 11 to U1 pin 29 | connected | not checked |
| U8 pin 12 to U1 pin 20 | connected | not checked |
| R44 to U1 pin 24 | connected at one end | confirmed |
| R48 to U1 pin 25 | connected at one end | confirmed |
| R49 to U1 pin 26 | connected at one end | confirmed |
| U11 pin 5 to U1 pin 27 | connected | not checked |
| R47 to U1 pin 22 | connected at one end | **not** connected, 400 kohm. The pin was our guess |
| R47 to U1 pin 35 | not known | connected |
| R9 to U1 pin 9 | connected at one end | not checked |
| U13 pin 5 to U1 pin 7 | connected | confirmed. A first reading was on the wrong leg |
| R34 to U1 pin 8 | connected at one end | confirmed |
| U13 pin 5 to C31 | not connected | confirmed, 13 kohm |
| U13 pin 5 to R36, end toward C27 | connected | confirmed |
| R36, end away from C27, to D12, end away from D11 | connected | confirmed |
| D11 to R34, both ends | connected | confirmed |
| C32 to U1 pin 8 | connected at one end | confirmed |
| C28 and C31, plain ends, to ground | connected | confirmed |
| U13 pin 5 to R35 | connected | confirmed |
| R35 to C31 | connected at one end | **not** connected |
| U1 pin 7 to C31 | connected at one end | **not** connected |
| C31 to D12 | connected at one end | confirmed |
| C29 to U13 pin 1 | connected at one end | confirmed |
| U13 pin 3 to R33 | connected at one end | **not** connected; R33 goes to U13 pin 4 |
| U13 pin 3 to R31 | connected at one end | **not** connected, 5 kohm |
| R32 to C24 | connected at one end | **not** connected, 3 kohm |
| C24, stripe end, to R32, end toward J2 | our guess | **not** connected |
| C24, plain end, to R31, both ends | our guess | **not** connected |
| C24, plain end, to U13 pin 3 | our guess | **not** connected |
| U13 pin 4 to ground (J9) | connected | confirmed |
| R33, end toward the microphone, to ground (J9) | **not** connected | connected, netlist corrected |
| U13 pin 3 to the join of R32 and R33 | **not** connected | connected, netlist corrected |
| R32, end toward J2, to 5 V | connected | **not** connected, 8 kohm, netlist corrected |
| C24, stripe end, to ground | not connected | about 1 kohm. A first reading of 543 kohm was probably poor contact |
| C24, plain end, to ground | connected | **not** connected, 5 kohm, netlist corrected |
| C24, plain end, to R32, end toward J2 | connected | confirmed |
| C24, stripe end, to R31, end toward the microphone | connected | confirmed |
| R31, end toward J2, to 5 V (VR1 pin 3) | connected | confirmed |
| R31, both ends, to ground | one end connected | **not** connected, 1 kohm and 500 ohm |
| R36, end away from C27, to U1 pin 4 | not known | connected |
| U1 pin 34 to U1 pins 3, 22, 23, 30, 41, 42, 43, 64 and 65 | find the pin | not checked |
| U3 pin 6 to U1 pin 63 | connected | not checked |
| U3 pin 6 to U1 pin 61 | **not** connected | not checked |
| U3 pin 4 to U3 pin 8 | connected | not checked |
| U3 pin 10 to U5 pin 20 | connected | not checked |
| U7 pin 13 to C17 | connected at one end | confirmed |
| U7 pin 12 to U7 pin 1 | connected | confirmed |
| U7 pin 2 to R8 | connected at one end | confirmed |
| U7 pin 9 to U1 pin 18 | connected | confirmed |
| U7 pin 8 to U2 pin 8 | connected | confirmed in two steps |
| U7 pin 11 to U2 pin 13 | connected | confirmed in two steps |
| U7 pin 11 to J5 pin 13 | connected | confirmed |
| U7 pin 10 to J1 pin 7 | connected | confirmed |
| J5 pin 16 to J1 pin 8 | connected | confirmed |
| J5 pin 18 to U1 pin 17 | connected | confirmed |
| U10 pin 4 to J1 pin 10 | connected | confirmed |
| VR2 pin 1 to J1 pin 8 | connected | confirmed |

U5 has two round marks. Pin 1 is at the end with the notch, beside the round mark on that end.

## Sources

- [Probotics FAQ](../../../docs/personalrobots.com/faq/20-external_port.txt), for the J2 pinout
- Intel [8XC196KC datasheet](https://datasheets.chipdb.org/Intel/MCS96/DATASHTS/27094205.PDF), for the 68-pin package. The board has an N80C196KB16.
- Siemens [T7C relay datasheet](https://static.chipdip.ru/lib/298/DOC011298107.pdf)
- Allegro UDN2998W datasheet 29319.6B

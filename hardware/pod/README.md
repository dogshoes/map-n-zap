# Cye communication pods

A pod connects the serial port of a PC to a Probotics Cye robot through a radio link. There are two revisions:

- [Rev 1](rev1/README.md): the board has the mark "CYE Robot Base, EPD REV 1". The chip date codes are 1998.
- [Rev 2](rev2/README.md): the board has the mark "CYE Radio Pod Board, EPD REV 2". The date code 42-99 is probably October 1999.

**Status:** We made both sets of files from original boards. The circuits pass a simulation. We did not apply power to the originals. Nobody has made a board from these files.

## Safety

> **WARNING (rev 1):** The power input connects directly to the exposed "TO ROBOT +" plate. We see no fuse. Do not let metal touch both plates while the adapter is connected.

> **WARNING (rev 2):** The pod has no reverse-polarity protection. Before you connect the adapter, measure its plug. The center must be positive.

## How the pods work

A 9 V DC adapter supplies each pod. A 78L05 regulator makes 5 V. The radio link uses 903.37 MHz.

| Direction | Signal path |
|---|---|
| PC to robot | PC serial port → U1 (MAX232, RS-232 to 5 V logic) → J1 (Linx TXM-900-HP series transmitter) → robot |
| Robot to PC | Robot → J4 (Linx RXM-900-HP series receiver) → U1 (MAX232, logic to RS-232) → PC serial port |

A pod sends the bytes through without change. It has no processor that handles messages. The PC software makes the message frames, the CRC and the retries.

Both directions use the same frequency. Thus, only one side can transmit at a time. The transmitter must come on for each message, and go off before the reply. The revisions do this in different ways.

## Differences

| Item | Rev 1 | Rev 2 |
|---|---|---|
| Transmitter control | The PC, with DTR | Automatic, from the transmit data |
| Receiver | Always on | Off while the pod transmits |
| Echo to the PC | Yes (simulation result) | No |
| Antennas | Two wires, one for each radio module | One antenna, with an antenna switch (U3) |
| Serial signals | Transmit, receive, DTR, ground | Transmit, receive, ground |
| Cables | Soldered | Jacks |
| Baud rate | 9600 | 19200 |
| Charging contacts | Pads only on the examined board | None |

The baud rates come from [an October 2000 forum message](../../docs/personalrobots.com/forum/cye-sr-and-nt4.txt). It identifies the first pod by its "2 wires sticking up" and the second by its "single black pole".

## Transmitter control and DTR

DTR (Data Terminal Ready) is a control line of the serial port. This document uses two terms for its level:

- **DTR set:** DTR has a positive voltage.
- **DTR clear:** DTR has a negative voltage.

In the software, "on" can mean either level. Thus, this document does not use "on" or "off" for DTR.

### Rev 1: the PC controls the transmitter

The DTR signal goes from the P1 DTR pad through FIL3 to U1 pin 8. U1 inverts the signal. U1 pin 9 connects to J1 pin 7, the power-down input of the transmitter.

| DTR at the pod | J1 pin 7 | Transmitter |
|---|---|---|
| DTR set | Low | Off |
| DTR clear | High | On |
| Not connected (simulation result) | High | On |

An internal pulldown on the U1 input causes the last result. Thus, the PC must hold DTR set while the pod receives.

For each message, this sequence occurs:

1. The PC clears DTR. The transmitter comes on.
2. The PC waits for the time `DTRONDELAY`.
3. The PC sends the message.
4. The PC waits until it has sent the full message. It then waits for the time `DTROFFDELAY`.
5. The PC sets DTR. The transmitter goes off.
6. The robot sends its reply.

While the transmitter is on, it uses the shared frequency. This can block the replies from the robot.

The DTR wire in the rev 1 cable is red. We did not see the far end of the cable. On a standard PC DB-9 connector, DTR is pin 4. A cable with only transmit, receive and ground cannot operate rev 1 correctly.

### Rev 2: the data controls the transmitter

Rev 2 has no DTR wire. The DTR input of U1 (pin 8) connects to ground. The DTR level of the PC has no effect.

1. The first low bit (the start bit) discharges C14 through D1.
2. U4 sets the transmitter on and the receiver off. It also moves the antenna switch.
3. After the data stops, C14 charges through R3.
4. The pod goes back to receive mode.

In a simulation with C14 = 0.1 uF, the transmitter comes on 22 us after the first low bit. The pod goes back to receive mode about 1.5 ms after the message. We did not measure the value of C14.

If the serial cable is idle or disconnected, rev 2 stays in receive mode. This is different from rev 1, which transmits if its DTR wire is disconnected.

### Software settings

Put these settings in the `[GENERAL]` section of the INI file for `cyesrv` (program `RRRSrv`/`CyeSrv`).

| Setting | Rev 1 | Rev 2 | Program default |
|---|---|---|---|
| `BAUDRATE` | 9600 | 19200 | 9600 |
| `DTRENABLE` | `ON` | `OFF` | `OFF` |
| `INVERTDTR` | `ON` | `OFF` | `OFF` |
| `DTRONDELAY` (ms) | 3 | Not used | 3 |
| `DTROFFDELAY` (ms) | 10 | Not used | 3 |
| `FULLDUPLEX` | `OFF` | `OFF` | `OFF` |

- `DTRENABLE=ON` makes the software change DTR for each message.
- `INVERTDTR=ON` makes the software clear DTR to transmit, then set DTR. Rev 1 needs both settings because U1 inverts.
- The defaults are not correct for either pod.
- The rev 1 values come from [a 2002 forum message](../../docs/personalrobots.com/forum/radio-link-not-working.txt). The person who tried them still had a problem.
- The rev 2 values come from the forum and the [rev 2 README](rev2/README.md).
- In this project, nobody has tested either set with an original pod.
- `ENCODE` depends on the robot, not on the pod. The rev 2 README uses 1. Older robots have no address, and Probotics said to use 0 for them.

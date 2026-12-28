# How to read the Cye SR firmware chip

These notes tell you how to copy the program from chip U6 on the Cye SR robot board.

**Status (December 2026):** Nobody has done this procedure yet. The notes come from the datasheet, from photos of the board and from product pages.

## The chip

| Item | Value |
|---|---|
| Position | U6, in a 32-pin PLCC socket |
| Marking | Atmel AT27C512R-90JC, date code 9904 |
| Type | EPROM that you can write one time only. It is not flash memory. It has no window, so you cannot erase it. |
| Size | 64K x 8 (65,536 bytes) |
| Read supply | 5 V. A read does not need a high voltage. |
| Write supply | VCC 6.5 V and VPP 13 V |
| Chip ID | Manufacturer 1E, device 0D |

The processor (U1, Intel N80C196KB16) has no program of its own. U6 holds all of the firmware. We know of no other copy.

> **WARNING:** Do not write to the original chip. A write can only change a 1 bit to a 0 bit, and you cannot reverse it.

## Parts

| Part | Notes |
|---|---|
| Reader | See "Readers" below |
| PLCC-32 adapter | PLCC-32 to DIP-32, or PLCC-32 to DIP-28. The type controls the chip name that you use. See "Adapter". |
| PLCC extraction tool | Do not use a screwdriver |
| Anti-static wrist strap | |
| New AT27C512R-70JU chips | For the test and for a copy. You can write each chip one time, so get some spares. About $3 each in December 2026. |

### Readers

| Reader | Reads | Writes | Notes |
|---|---|---|---|
| Arduino Mega 2560 | Yes | No | It has sufficient 5 V pins, and no high voltage. It needs a sketch, which we have not written. |
| XGecu T48 (TL866-3G) | Yes | Yes | Linux software: [minipro](https://gitlab.com/DavidGriffith/minipro). XGecu gives its Amazon, eBay and AliExpress stores on its [dealer page](http://www.xgecu.com/en/TL866_Dealer.html). We found no official US distributor. |
| Batronix BX40 Bagero II | Yes | Yes | More expensive. The manufacturer supplies Linux software. |

There are reports of counterfeit TL866II+ units. Thus, do not buy that older model.

### Adapter

There are two types. `minipro` has a different chip name for each one:

| Adapter | Connections | Name in `minipro` |
|---|---|---|
| PLCC-32 to DIP-32, in many T48 kits | Each pin goes to the pin with the same number | `AT27C512R@PLCC32` |
| PLCC-32 to DIP-28, for the 27C512 | As in the table below | `AT27C512R@DIP28` |

> **WARNING:** Use the name that agrees with the adapter. The incorrect name puts power on the incorrect pins.

The names come from the `minipro` chip database, December 2026. We think that the `@PLCC32` name is for the DIP-32 adapter, because it uses a different pin protocol from the `@DIP28` name. Make sure with a new chip first.

This table is from the Atmel datasheet (0015O, December 2007). Use it to check a DIP-28 adapter with a meter before you install a chip. For a DIP-32 adapter, make sure that each pin connects to the same number.

| Signal | PLCC-32 | DIP-28 | | Signal | PLCC-32 | DIP-28 |
|---|---|---|---|---|---|---|
| A15 | 2 | 1 | | VCC | 32 | 28 |
| A12 | 3 | 2 | | A14 | 31 | 27 |
| A7 | 4 | 3 | | A13 | 30 | 26 |
| A6 | 5 | 4 | | A8 | 29 | 25 |
| A5 | 6 | 5 | | A9 | 28 | 24 |
| A4 | 7 | 6 | | A11 | 27 | 23 |
| A3 | 8 | 7 | | /OE, VPP | 25 | 22 |
| A2 | 9 | 8 | | A10 | 24 | 21 |
| A1 | 10 | 9 | | /CE | 23 | 20 |
| A0 | 11 | 10 | | O7 | 22 | 19 |
| O0 | 13 | 11 | | O6 | 21 | 18 |
| O1 | 14 | 12 | | O5 | 20 | 17 |
| O2 | 15 | 13 | | O4 | 19 | 16 |
| GND | 16 | 14 | | O3 | 18 | 15 |

PLCC pins 1, 12, 17 and 26 have no signal. Do not connect pins 1 and 17.

## Test the reader first

Do this test with a new AT27C512R-70JU:

1. Read the chip. All bytes must be `FF`.
2. If the reader can write, write a test file. Read the chip again and compare the two files.

## Remove the chip

1. Disconnect the battery. Both battery wires are black, so put a label on each one first.
2. Put on the wrist strap.
3. Take a photo of U6. Make sure that it shows the pin 1 dot and the angled corner.
4. Put the tool in the two corner slots of the socket. Lift each side a small quantity at a time.

## Read the chip

These commands are for the T48 with `minipro`.

1. Make sure that the chip name is in the list. Use the name for your adapter.

   ```
   minipro -L AT27C512
   ```

2. Install the adapter as the programmer's diagram shows.
3. Read the chip three times. Remove and install the chip in the adapter between reads.

   ```
   minipro -p "<chip name>" -r cye-sr-1.bin
   minipro -p "<chip name>" -r cye-sr-2.bin
   minipro -p "<chip name>" -r cye-sr-3.bin
   ```

> **WARNING:** Do not use the `-w` option while the original chip is in the programmer.

If the software reports an incorrect chip ID, stop. Examine the adapter and the chip position. Do not ignore the error. The ID check puts approximately 12 V on pin A9, so an incorrect adapter or chip name can cause damage.

## Examine the files

```
stat -c '%s %n' cye-sr-*.bin
sha256sum cye-sr-*.bin
```

- Each file must have 65,536 bytes.
- The three checksums must be the same.
- The data must not be all `FF` or all `00`. Large areas of `FF` can be normal, because the RAM uses part of the same 64 KB address range.
- On the 80C196KB, the program starts at address `2080` hex. We expect the same address in the file, but the board could connect the address lines differently.

## After the read

- Write a new AT27C512R-70JU from the file. Read it again and compare the checksums.
- Use the copy in the robot. Keep the original in an anti-static bag.
- Do not put the firmware file in this repository yet. The PC software has the GPL license, but we have not found a license for the robot firmware.

## Replacement chips

Stock and production status are from December 2026. Nobody has tried any of these chips in a Cye.

| Chip | Can erase | Fits the socket | Notes |
|---|---|---|---|
| Microchip AT27C512R-70JU | No | Yes | Use this chip for the permanent copy. It has the same size, package and pins as the original, and it is faster. DigiKey shows it as active. |
| Winbond W27C512P-45Z | Yes, at 14 V | Yes | Good for experiments. It appears to be out of production, and we found it at resellers only. Chips sold as new can be used or have false marks. Erase, write and verify each one before use. |
| SST27SF512-70-3C-NHE | Yes, at 12 V | Yes | The datasheet gives a minimum of 1,000 write cycles. It appears to be out of production. |
| Greenliant GLS27SF512-70-3C-NHE | Yes | Yes, as for the SST chip | Sources do not agree about whether it is still made. Ask Greenliant. |
| Microchip SST39SF010A-70-4C-NHE | Yes | **No** | It is still made, but the pins are different. It needs an adapter board, which we have not designed. Do not install it directly in the socket. |

We compared the pins of the W27C512P and the SST27SF512 with the table in "Adapter". All the signals are on the same pins.

- The "P" in W27C512P is important. The W27C512 without the "P" is usually the DIP-28 package, which does not fit the socket.
- Do not buy chips that are sold as "programmed". You cannot write an AT27C512R again.
- With a PLCC-32 to DIP-32 adapter, the `minipro` names are `W27C512@PLCC32` and `SST27SF512@PLCC32`.

## Sources

- [AT27C512R datasheet, copy at 100y.com.tw](https://www.100y.com.tw/pdf_file/34-ATMEL-AT27C512R.pdf)
- [AT27C512R at Microchip](https://microchip.com/en-us/product/AT27C512R)
- [AT27C512R-70JU at DigiKey](https://www.digikey.com/en/products/detail/microchip-technology/AT27C512R-70JU/1008619)
- [W27C512 datasheet, Winbond, January 2006](https://www.rcscomponents.kiev.ua/datasheets/W27C512-45Z.pdf)
- [SST27SF512 datasheet, SST, September 2008](https://static.moates.net/zips/27SF512.pdf)
- GLS27SF512 status: [Octopart](https://octopart.com/gls27sf512-70-3c-nhe-greenliant-19659472) and [Datasheets.com](https://www.datasheets.com/greenliant)
- [minipro manual](https://www.mankier.com/1/minipro)
- [Parts list for this board](bom.csv)

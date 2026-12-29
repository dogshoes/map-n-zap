### Mock Robot

Stands in for a Cye on a serial port, so that Map-N-Zap can be run and tested on Linux, under Wine, without a robot.

It is based on Map-N-Zap's source code, not on the robot's firmware.  It shows which commands are sent, but not how a real Cye responds to them.  Fixes that affect movement still need to be tested on a real robot.

* `mock_robot.py`:  The mock robot.  It needs Python 3.
* `modem_shim.c`:  Answers Wine's requests for modem signals such as DTR, which the mock robot's port doesn't have.

#### Setting up

Install Map-N-Zap in Wine first, as described in [Running](../../README.md#running).

Build the shim as a 32-bit library, because Map-N-Zap is a 32-bit program.  On Debian and Ubuntu this needs the `gcc-multilib` package.

    gcc -m32 -shared -fPIC -o /tmp/modem_shim.so tools/mock-robot/modem_shim.c

Point Wine's COM1 at the mock robot's port, then restart Wine:

    wine reg add 'HKLM\Software\Wine\Ports' /v COM1 /d /tmp/ser_COM1 /f
    wineserver -k

Run CyeSrv.exe once and close it, so that it creates `CyeSrv.INI` in Wine's `windows` directory.  Then change these settings in it:

    PORT=COM1
    ENCODE=1
    BAUDRATE=9600
    FULLDUPLEX=OFF

CyeSrv registers itself each time it starts.  Under Wine, Map-N-Zap can't connect to it while this entry is present, so remove it after CyeSrv has started:

    wine reg delete 'HKCR\CLSID\{F300B090-6343-11D0-8461-707D42000000}\InprocHandler32' /f

#### Running

Start the mock robot before CyeSrv and Map-N-Zap.  Press Ctrl+C to stop it.

    python3 tools/mock-robot/mock_robot.py COM1

Then, from the directory containing Map-N-Zap:

    LD_PRELOAD=/tmp/modem_shim.so wine CyeSrv.exe &
    LD_PRELOAD=/tmp/modem_shim.so wine Map-N-Zap.exe

Messages about the shim having the wrong ELF class are harmless.  They come from Wine's 64-bit programs.

The mock robot prints what it is told to do, with the time in seconds since it started.

You can give it more than one port, from COM1 to COM4.  All of them share one robot.

| Port | Effect |
|---|---|
| `COM1` | Available from the start |
| `COM1@10` | Appears after 10 seconds |
| `COM1-30` | Is unplugged after 30 seconds |
| `COM1!` | Receives messages but never answers |

#### Options

| Option | Effect |
|---|---|
| `--start X,Y[,DEGREES]` | Starting position, in tenths of an inch, and heading.  The default is 0,0,0.  If X is negative, write it as `--start=-5,0`. |
| `--battery N` | Battery reading from 0 to 255.  The voltage is 9.7 + 0.01919 x N. |
| `--charge N` | Charge state.  1 and 2 mean the robot is on its charger.  This also needs `--revision 9` or later. |
| `--revision N` | Software revision to report when Map-N-Zap connects |
| `--no-wall` | Never finish a check-in |
| `--send SECONDS:HEX` | Send a message at this time.  You can use it more than once. |
| `--verbose` | Print every command |

Messages for `--send` start with the command character.  For example, `--send 30:4f0101` reports an obstacle after 30 seconds, because `4f` is the letter O.  The characters are listed in `RRRSrv/RRRConst.h`.

#### Limits

* It only supports `ENCODE=1`, and doesn't check the baud rate.
* The radio pod and lost messages aren't imitated.
* It moves along a route at a steady rate, whatever speed it is given.  Turns, check-ins and driving to a single point happen at once.
* Obstacles and walls on the map don't stop it.
* It doesn't imitate wheel slip, so it can't be used to test the slip calibration.
* It acknowledges commands that it doesn't imitate.  Use `--verbose` to see them.

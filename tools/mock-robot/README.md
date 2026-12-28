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

Start the mock robot before CyeSrv and Map-N-Zap.  This runs it for 10 minutes:

    DRIVE=1 START=0,0 python3 -W ignore tools/mock-robot/mock_robot.py 600 COM1

Then, from the directory containing Map-N-Zap:

    LD_PRELOAD=/tmp/modem_shim.so wine CyeSrv.exe &
    LD_PRELOAD=/tmp/modem_shim.so wine Map-N-Zap.exe

Messages about the shim having the wrong ELF class are harmless.  They come from Wine's 64-bit programs.

The first argument is how many seconds to run for.  It is followed by one or more ports, from COM1 to COM4:

| Port | Effect |
|---|---|
| `COM1` | Available from the start |
| `COM1@10` | Becomes available after 10 seconds |
| `COM1-30` | Is unplugged after 30 seconds |
| `COM1!` | Receives messages but never answers |

All of the ports share one robot position.

#### Options

These are environment variables.  Without `DRIVE`, the mock robot only connects and acknowledges messages, and the other options have no effect.

| Variable | Effect |
|---|---|
| `DRIVE=1` | Follow routes and report the position |
| `START=x,y` | Starting position, in tenths of an inch.  Without it, the robot starts where Map-N-Zap says it is. |
| `H0` | Starting heading, in radians |
| `REV` | Software revision to report.  CyeSrv only reads `CHG` from revision 9 or later. |
| `BAT` | Battery reading from 0 to 255.  The voltage is 9.7 + 0.01919 x `BAT`. |
| `BATAT` | Seconds until `BAT` applies |
| `CHG` | Charge state.  1 and 2 mean the robot is on its charger. |
| `VEL=1` | Turn as directed by wheel speeds and turn commands |
| `TURN=1` | Turn when given a heading |
| `NOCAL=1` | Never finish a check-in |
| `PHYS=1` | Imitate hitting a wall, and the errors measured by the slip calibration |
| `TRUETICKS` | The size of the error for `PHYS`.  The default is 1210. |
| `ODD` | Messages to send, in hexadecimal and separated by commas.  Each starts with the command character. |
| `ODDAT` | Seconds until the first `ODD` message.  The default is 22. |
| `TUNE=1`, `TUNEEND=1` | Send an `X` message for each group of notes, or a task result after the last one |
| `LOGALL=1` | Log every command, not only the main ones |

#### Limits

* It only supports `ENCODE=1`, and doesn't check the baud rate.
* The radio pod and lost or damaged messages aren't imitated.
* It moves from point to point along a route without imitating speed or acceleration.
* Obstacles on the map don't stop it.

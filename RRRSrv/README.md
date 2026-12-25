## CyeSrv.exe

This project compiles CyeSrv.exe, the server which handles wireless communication with the Cye robot.  A single CyeSrv.exe allows multiple programs (running [CyeCom.ocx](../RRRCom)) to communicate with one or many robots within range.

### Compiling and Registering

This program is a DCOM server that exports [CyeSrv.Document](CyeSrv.odl) allowing [CyeCom.ocx](../RRRCom) to dispatch calls to the server.  In order to allow this to happen CyeSrv.exe needs to be registered with the system.  After registration CyeSrv.exe will launch and exit automatically with any program making use of [CyeCom.ocx](../RRRCom).

CyeSrv.exe registers itself whenever it is started without any arguments.  Run it once as Administrator, after which it can be closed.

    .\CyeSrv.exe

## Probotics' Map-N-Zap Cye Robot Control Software

![A view of the Cye robot on the Map-N-Zap grid showing areas the robot can navigate to.](https://raw.github.com/dogshoes/map-n-zap/screenshots/masthead.png)

### An Explanation is in Order

Probotics Inc. released the Cye Personal Robot in 1999.  It's a little two-wheeled remote-controlled robot which can map and traverse a house.  The robot itself has no intelligence and is intrinsically tied to a computer running this, the Map-N-Zap software, to locomote.  The Cye has an innovative way of sensing its environment.  Rather than using tactile or optical ranging sensors to detect obstacles it instead has a sensitive rotary encoder on one of the wheels used to determine its position and whether it has run into something.

### Overview

This is the first and only open source release of Probotics Inc's Map-N-Zap application.  It is a mirror of version 2.1 from January 20th, 2000.   Minor changes have been made to remove use of proprietary software which could not be released.  In addition, some preliminary code to interface to Video For Windows devices has been added, which is not in the shipped version of 2.1.

This release is provided under the GNU General Public License, version 2.0.  Please read [LICENSE.txt](LICENSE.txt), which is included, for details.

### Development Environment

This source code was originally developed under Microsoft Visual C++ 6 and later migrated to Visual C++ 2008.  It now builds with CMake and current versions of Visual C++.  To compile the project you will need [Visual Studio](https://visualstudio.microsoft.com/) 2026 with the following installed:

* The "Desktop development with C++" workload, which includes CMake and the Windows SDK
* The "C++ MFC for x64/x86" component

No other downloads are necessary.

Then run the following from a Developer Command Prompt:

    cmake --preset windows
    cmake --build --preset release

The first command also generates a Visual Studio solution in the build directory, which can be used instead of the second.  The programs can only be built as 32-bit, because Map-N-Zap uses a 32-bit ActiveX control.  They require Windows 10 or later.

### Running

Map-N-Zap needs its data files and several registered components to run.  Create a directory with everything required:

    cmake --install build --config Release --prefix package

Install Microsoft's [Visual C++ Redistributable (x86)](https://aka.ms/vc14/vc_redist.x86.exe) if you don't have Visual Studio.  Then, from that directory in an Administrator Command Prompt, register the components.  CyeSrv.exe registers itself when it is started, and can be closed afterwards.

    regsvr32 richtx32.ocx
    regsvr32 CyeCom.ocx
    CyeSrv.exe

Finally start Map-N-Zap.exe from within that directory.  GitHub Actions also provides this directory as a download from each successful Release build.

### Contents

The **[RobotWorld](RobotWorld)** directory contains the source code for Map-N-Zap.exe.  This is the main GUI and command software for the Cye robot.

The **[RobotWorld/FlowZap](RobotWorld/FlowZap)** directory contains the source code for the Flow Zap script editor used in Map-N-Zap.exe and in the free-standing Flow Zap script editor FlowChart.exe.

The **[RRRCom](RRRCom)** directory contains the source code for the CyeCom.ocx control which provides an API to control the Cye robot.

The **[RRRSrv](RRRSrv)** directory contains the source code for the CyeSrv.exe radio interface and communications server.

The **[tools/mock-robot](tools/mock-robot)** directory contains a mock robot for testing Map-N-Zap on Linux without a Cye.
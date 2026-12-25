add_executable(CyeSrv WIN32
    ../RobotWorld/RothMath.cpp
    ../RobotWorld/RothMath.h
    ../RobotWorld/RRDim.h
    AboutDlg.cpp
    AboutDlg.h
    ChildFrame.cpp
    ChildFrame.h
    CyePath.cpp
    CyePath.h
    MainFrame.cpp
    MainFrame.h
    ProtocolDiagnostics.cpp
    ProtocolDiagnostics.h
    resource.h
    RobotComm.cpp
    RobotComm.h
    RRRClist.cpp
    RRRClist.h
    RRRComEngine.cpp
    RRRComEngine.h
    RRRComm.cpp
    RRRComm.h
    RRRConst.h
    RRRMsg.cpp
    RRRMsg.h
    RRRSrv.cpp
    RRRSrv.h
    RRRSrv.rc
    RRRSrvCom.cpp
    RRRSrvCom.h
    RRRSrvDoc.cpp
    RRRSrvDoc.h
    RRRSrvView.cpp
    RRRSrvView.h
    StdAfx.cpp
    StdAfx.h
    Trayicon.cpp
    Trayicon.h
)

target_link_libraries(CyeSrv PRIVATE MapNZapOptions winmm)
target_include_directories(CyeSrv PRIVATE ../RobotWorld)
target_precompile_headers(CyeSrv PRIVATE StdAfx.h)

add_type_library(CyeSrv CyeSrv.odl CyeSrv.tlb)

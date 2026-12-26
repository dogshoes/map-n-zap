add_library(CyeCom MODULE
    ../RRRSrv/RRRConst.h
    CyeCom.def
    cyesrv.cpp
    cyesrv.h
    RRRCom.cpp
    RRRCom.h
    RRRCom.rc
    RRRComCtl.cpp
    RRRComCtl.h
    RRRComPpg.cpp
    RRRComPpg.h
    RRRDispID.h
    RRREventQueue.cpp
    RRREventQueue.h
    RRRPath.cpp
    RRRPath.h
    StdAfx.cpp
    StdAfx.h
)

set_target_properties(CyeCom PROPERTIES SUFFIX ".ocx")
target_compile_definitions(CyeCom PRIVATE _USRDLL)
target_link_libraries(CyeCom PRIVATE MapNZapOptions)
target_include_directories(CyeCom PRIVATE ../RRRSrv)
target_precompile_headers(CyeCom PRIVATE StdAfx.h)

# RRRCom.rc embeds the type library in the control.
add_type_library(CyeCom CyeCom.odl CyeCom.tlb RRRDispID.h hlp/CyeCom.hh)
set_source_files_properties(RRRCom.rc PROPERTIES
    OBJECT_DEPENDS "${CMAKE_CURRENT_BINARY_DIR}/CyeCom.tlb")

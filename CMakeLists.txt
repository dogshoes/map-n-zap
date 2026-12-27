cmake_minimum_required(VERSION 3.24)

project(MapNZap VERSION 2.1 LANGUAGES CXX RC)

# The projects depend on MFC, which only ships with Visual C++.
if(NOT MSVC)
    message(FATAL_ERROR "Map-N-Zap requires the Microsoft Visual C++ compiler and MFC.")
endif()

# Map-N-Zap hosts richtx32.ocx, a control Microsoft only ever published as a
# 32-bit binary.  An in-process control can't be loaded into a 64-bit program.
if(NOT CMAKE_SIZEOF_VOID_P EQUAL 4)
    message(FATAL_ERROR
        "Map-N-Zap can only be built as a 32-bit program.  Configure with one of "
        "the presets in CMakePresets.json, or pass \"-A Win32\" to CMake.")
endif()

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(CMAKE_RUNTIME_OUTPUT_DIRECTORY "${PROJECT_BINARY_DIR}/bin")
set(CMAKE_LIBRARY_OUTPUT_DIRECTORY "${PROJECT_BINARY_DIR}/bin")

# Link with MFC as a shared library, using its multi-byte character set variant.
set(CMAKE_MFC_FLAG 2)

include(cmake/TypeLibrary.cmake)

add_library(MapNZapOptions INTERFACE)
target_compile_definitions(MapNZapOptions INTERFACE
    _AFXDLL
    _MBCS)
target_compile_options(MapNZapOptions INTERFACE
    $<$<COMPILE_LANGUAGE:CXX>:/MP>
    $<$<COMPILE_LANGUAGE:CXX>:/W3>)

add_subdirectory(RRRSrv)
add_subdirectory(RRRCom)
add_subdirectory(RobotWorld)
add_subdirectory(RobotWorld/FlowZap)

set_property(DIRECTORY PROPERTY VS_STARTUP_PROJECT Map-N-Zap)

include(cmake/Package.cmake)

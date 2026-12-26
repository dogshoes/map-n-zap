# Assembles a folder which Map-N-Zap can be run from:
#
#     cmake --install build --config Release --prefix <folder>
#
# Map-N-Zap finds its data relative to the working directory.

install(TARGETS CyeCom CyeSrv FlowChart Map-N-Zap
    RUNTIME DESTINATION .
    LIBRARY DESTINATION .)

install(FILES
    LICENSE.txt
    RobotWorld/rover.dat
    vendor/richtx32.ocx
    DESTINATION .)

install(DIRECTORY
    RobotWorld/Laygo
    RobotWorld/Maps
    "RobotWorld/Robot Bitmaps"
    RobotWorld/Samples
    RobotWorld/Sounds
    DESTINATION .)

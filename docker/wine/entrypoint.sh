#!/bin/sh
# Registers the components of the package in /app, then runs a program from it.
set -e

if [ ! -f CyeSrv.exe ]; then
    echo "Mount a folder containing Map-N-Zap at /app." >&2
    exit 1
fi

# Without a display, use a virtual one.  Its files are left behind when a
# container is stopped.
if [ -z "$DISPLAY" ]; then
    export DISPLAY=:99
    rm -f /tmp/.X99-lock /tmp/.X11-unix/X99
    Xvfb "$DISPLAY" -screen 0 1280x1024x24 >/dev/null 2>&1 &
    until [ -S /tmp/.X11-unix/X99 ]; do sleep 0.1; done
fi

wine regsvr32 /s richtx32.ocx
wine regsvr32 /s CyeCom.ocx

# CyeSrv registers itself when it starts.  Map-N-Zap can't connect to it under
# Wine while this part is registered, so remove it.
handler='HKCR\CLSID\{F300B090-6343-11D0-8461-707D42000000}\InprocHandler32'
wine reg delete "$handler" /f >/dev/null 2>&1 || true
wine CyeSrv.exe &
tries=0
until wine reg delete "$handler" /f >/dev/null 2>&1; do
    tries=$((tries + 1))
    if [ "$tries" -ge 30 ]; then
        echo "CyeSrv.exe didn't register itself." >&2
        exit 1
    fi
    sleep 1
done

exec wine "$@"

#!/bin/sh
# Simulates the circuit in the saved board with ngspice, in Docker.
cd "$(dirname "$0")/.." || exit 1
exec docker run --rm --network none --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD:/w:ro" -w /tmp kicad/kicad:9.0 python3 /w/sim/simulate.py 2>/dev/null

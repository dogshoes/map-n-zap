#!/bin/sh
# Regenerate board, design-rule report, Gerbers and pictures with KiCad 9 in Docker.
set -e
cd "$(dirname "$0")/.."
docker run --rm --network none --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD:/w" -w /w/kicad kicad/kicad:9.0 sh -ec '
python3 build_board.py
B=cye_robot_sr.kicad_pcb
kicad-cli pcb drc --severity-all --format report -o drc.rpt $B
mkdir -p ../gerber
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,Edge.Cuts --no-protel-ext -o ../gerber/ $B
kicad-cli pcb export drill --excellon-separate-th -o ../gerber/ $B
kicad-cli pcb render --side top --width 2400 --height 1000 --zoom 2.4 -o ../board-front.png $B
kicad-cli pcb render --side bottom --width 2400 --height 1000 --zoom 2.4 -o ../board-back.png $B'

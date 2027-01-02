#!/bin/bash
set -euo pipefail
out=$PWD
tmp=$(mktemp -d)
unzip -qo Gerber_PCB1.zip -d "$tmp"
cd "$tmp"
draw() {
 local side=$1 name=$2 dpi=$3 origin=$4 pixels=$5
 shift 5
 gerbv -x png -u mm -a -D "$dpi" -O "$origin" -w "$pixels" -b '#103c35' -o "$name.png" \
 -f '#b0cac8ff' Gerber*GKO -f '#0c1822ff' Drill_NPTH* -f '#0c1822ff' Drill_PTH_Through.DRL -f '#143a37ff' Drill_PTH_Through_Via.DRL \
 -f '#fbf7eaff' Gerber*G${side}O -f '#dfa753ff' Gerber*G${side}S -f '#136455ff' Gerber*G${side}L
 if [ "$side" = B ]; then ffmpeg -y -loglevel error -i "$name.png" -vf hflip -frames:v 1 "$out/$name.png"; else cp "$name.png" "$out/"; fi
}
draw T top 381 0x0 1980x1020
draw B bottom 381 0x0 1980x1020
draw T C8-C50 1905 61x3 1875x1050
draw T U1-LED 635 21x52 1875x425
draw B U1-bottom 762 20x40 1560x870
draw T C16-silk 2032 110x25 880x1600

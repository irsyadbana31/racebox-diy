#!/bin/bash
set -euo pipefail
out=$PWD
tmp=$(mktemp -d)
unzip -qo Gerber_PCB1.zip -d "$tmp"
trap 'rm -rf "$tmp"' EXIT
# Highlight rings only in the two review maps. Never edit fabrication files.
python3 - "$tmp/stitch.DRL" <<'END'
import csv,sys
with open(sys.argv[1],'w') as f:
 print('M48\nMETRIC,LZ,0000.00000\nT01C0.60000\n%\nG05\nG90\nT01',file=f)
 for r in csv.DictReader(open('contacts.csv')):
  print(f"X{float(r['x_mm']):.5f}Y{float(r['y_mm']):.5f}",file=f)
 print('M30',file=f)
END
python3 - "$tmp/thermal.DRL" <<'END'
import csv,sys
with open(sys.argv[1],'w') as f:
 print('M48\nMETRIC,LZ,0000.00000\nT01C0.50000\n%\nG05\nG90\nT01',file=f)
 for r in csv.DictReader(open('perimeter-contacts.csv')):
  print(f"X{float(r['x_mm']):.5f}Y{float(r['y_mm']):.5f}",file=f)
 print('M30',file=f)
END
cd "$tmp"
draw() {
 local side=$1 name=$2 dpi=$3 origin=$4 pixels=$5
 shift 5
 local mark=()
 if [[ "$name" == *-grid ]]; then mark=(-f '#64ffe6ff' stitch.DRL); fi
 gerbv -x png -u mm -a -D "$dpi" -O "$origin" -w "$pixels" -b '#103c35' -o "$name.png" \
 -f '#b0cac8ff' Gerber*GKO -f '#0c1822ff' Drill_NPTH* -f '#0c1822ff' Drill_PTH_Through.DRL -f '#040f16ff' Drill_PTH_Through_Via.DRL "${mark[@]}" \
 -f '#fbf7eaff' Gerber*G${side}O -f '#dfa753ff' Gerber*G${side}S -f '#136455ff' Gerber*G${side}L
 if [ "$side" = B ]; then ffmpeg -y -loglevel error -i "$name.png" -vf hflip -frames:v 1 "$out/$name.png"; else cp "$name.png" "$out/"; fi
}
draw T top 381 0x0 1980x1020
draw B bottom 381 0x0 1980x1020
draw T C8-C50 1905 61x3 1875x1050
draw T U1-LED 635 21x52 1875x425
draw B U1-bottom 762 20x40 1560x870
draw T C16-silk 2032 110x25 880x1600
draw T top-grid 381 0x0 1980x1020
draw B bottom-grid 381 0x0 1980x1020
draw T U2-EP 4572 41.5x6.5 1800x1620
draw T U6-EP 4572 61.5x7 1800x1620
for target in U2 U6; do
 if [ "$target" = U2 ]; then origin=41.5x6.5; else origin=61.5x7; fi
 gerbv -x png -u mm -a -D 4572 -O "$origin" -w 1800x1620 -b '#122331' -o "$out/$target-copper.png" \
 -f '#040f16ff' Drill_PTH_Through_Via.DRL -f '#42ffdeff' thermal.DRL -f '#efb962ff' Gerber*GTL
done

#!/bin/bash
# usage: run.sh STAGE2_DIR OUT_DIR WORK_DIR   (absolute paths). Applies the silkscreen to STAGE2_DIR/final.kicad_pcb, checks, DRC, renders.
# WORK_DIR must be under /tmp: KiCad's Python can write only there.
set -e; H=$(cd "$(dirname "$0")"; pwd); IN=$1; OUT=$2; W=$3; . "$H/../../layout/env.sh"; mkdir -p "$W/b" "$OUT/pictures"; N="nice -n 19 ionice -c3"
cp "$H"/*.py "$IN/final.kicad_pcb" "$W/"; cp "$IN"/final.kicad_{pro,dru} "$W/"
fp "$W/apply.py" "$W/final.kicad_pcb" "$W/b/final.kicad_pcb"
cp "$IN"/final.kicad_{pro,dru} "$W/b/"      # after saving: pcbnew rewrites the project file
fp "$W/geo.py" "$W/b/final.kicad_pcb" "$W/geo.json"; python3 "$W/check.py" "$W/geo.json" > "$W/check.txt"; grep -E 'BAD|MARK|VIA|failures' "$W/check.txt"
fp "$W/verify.py" "$W/b/final.kicad_pcb" "$W/final.kicad_pcb" > "$W/verify.txt"; grep -E 'FAIL|ERRORS|same as' "$W/verify.txt"
cp "$W"/b/final.kicad_{pcb,pro,dru} "$OUT/"
$N $CLI pcb drc --severity-all --format json -o "$W/drc.json" "$W/b/final.kicad_pcb" >/dev/null
python3 -c "import json,collections,sys;d=json.load(open(sys.argv[1]));print('DRC',dict(collections.Counter(v['severity']+' '+v['type'] for v in d['violations'])),'unconnected',len(d['unconnected_items']))" "$W/drc.json"
for s in top bottom; do $N $CLI pcb render --side $s --quality basic --background opaque -w 4600 --height 1600 --zoom 2.75 -o "$W/3d_$s.png" "$W/b/final.kicad_pcb" >/dev/null; done
python3 -c "
import sys;from PIL import Image;w,o=sys.argv[1:]
for s in('top','bottom'):
    i=Image.open(f'{w}/3d_{s}.png').convert('RGB');a,h=i.size;i.save(f'{o}/3d_{s}.png');i.crop((0,0,a//2+60,h)).save(f'{o}/zoom_{s}_left.png');i.crop((a//2-60,0,a,h)).save(f'{o}/zoom_{s}_right.png')" "$W" "$OUT/pictures"

. /tmp/claude-1000/s/355935164456/scratchpad/r5/env.sh; cd $LD
python3 -c "
import json,p54 as d
json.dump(dict(XL=d.XL,LAND=d.LAND,DX=10.0,U4X=d.X,P=d.P),open('w/placement.json','w'),indent=0)"
fp $LD/build.py $LD/w/v4.kicad_pcb $LD/w/placement.json $LD/w/s1.kicad_pcb 2>&1 | grep -vi "warn\|swig"
cp w/v4.kicad_pro w/s1.kicad_pro; cp w/v4.kicad_dru w/s1.kicad_dru
nice -n 19 ionice -c3 "$CLI" pcb drc --format json --severity-all --units mm -o w/s1.drc.json w/s1.kicad_pcb >/dev/null 2>&1; python3 drc.py w/s1.drc.json | grep -v "^unconn\|isolated"
fp $LD/dump.py $LD/w/s1.kicad_pcb $LD/w/s1.json 2>&1 | tail -1

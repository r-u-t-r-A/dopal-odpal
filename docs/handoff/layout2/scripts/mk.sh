. /tmp/claude-1000/s/355935164456/scratchpad/r2/env.sh
cd $LD; m=${1:-place}
fp $LD/mk.py $LD $m $LD/w/$m.kicad_pcb 2>&1 | grep -v Warn; cp proj/*.kicad_dru w/$m.kicad_dru; cp proj/*.kicad_pro w/$m.kicad_pro
fp $LD/dump.py $LD/w/$m.kicad_pcb $LD/w/$m.json 2>&1 | tail -1
"$CLI" pcb drc --format json --severity-all --units mm -o w/$m.drc.json w/$m.kicad_pcb >/dev/null 2>&1
python3 - $m <<'P'
import json,sys
d=json.load(open(f'w/{sys.argv[1]}.drc.json'))
for v in d['violations']:
    if 'silk' in v['type'] or v['type'] in('lib_footprint_issues','lib_footprint_mismatch'): continue
    print(v['type'],v['description'][-60:],'|',' || '.join(f"{a['description'][:60]} @{a['pos']['x']-160:.2f},{a['pos']['y']-100:.2f}" for a in v['items']))
P

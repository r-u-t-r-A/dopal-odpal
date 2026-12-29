cd /tmp/claude-1000/s/355935164456/scratchpad/floorplan
flatpak run --filesystem=/tmp --command=python3 org.kicad.KiCad $PWD/mk.py 2>&1 | tail -3
/home/ruter/.local/share/kicad-flatpak-shim/bin/kicad-cli pcb drc --format json --severity-all -o $PWD/drc.json $PWD/fit.kicad_pcb | tail -3
python3 - <<'P'
import json,collections
d=json.load(open('drc.json'));c=collections.Counter((v['type'],v['severity']) for v in d['violations']);print(c)
for v in d['violations']:
    if not v['type'].startswith(('silk','lib_','track','text')): print(v['type'],v['description'][:110],'|',' / '.join(i['description'][:60] for i in v['items']))
P

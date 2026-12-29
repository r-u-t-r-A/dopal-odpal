. /tmp/claude-1000/s/355935164456/scratchpad/layout/env.sh
cd $LD; fp $LD/build.py "$@" 2>&1 | grep -v Warn | tail -8
"$CLI" pcb drc --format json --severity-all --units mm -o $LD/w/drc.json $LD/w/w.kicad_pcb >/dev/null 2>&1
python3 - <<'P'
import json,collections
d=json.load(open('/tmp/claude-1000/s/355935164456/scratchpad/layout/w/drc.json'))
print(collections.Counter(v['type'] for v in d['violations']),'unconn',len(d['unconnected_items']))
n=0
for v in d['violations']:
    if 'silk' in v['type'] or v['type'] in('lib_footprint_issues','lib_footprint_mismatch'): continue
    n+=1
    if n>70: break
    i=v['items'];print(v['type'],v['description'][-60:],'|',' || '.join(f"{a['description'][:60]} @{a['pos']['x']-160:.2f},{a['pos']['y']-100:.2f}" for a in i))
c=collections.Counter()
import re
for u in d['unconnected_items']:
    m=re.search(r'\[(.*?)\]',u['items'][0]['description']);c[m.group(1) if m else '?']+=1
print(c)
P
fp $LD/dump.py $LD/w/w.kicad_pcb $LD/w/b.json

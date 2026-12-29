import json
d=json.load(open('/tmp/claude-1000/s/355935164456/scratchpad/layout/w/drc.json'))
for u in d['unconnected_items']:
    t=' || '.join(f"{a['description'][:60]} @{a['pos']['x']-160:.2f},{a['pos']['y']-100:.2f}" for a in u['items'])
    if '[GND]' in t or '5V_PA' in t: print(t)

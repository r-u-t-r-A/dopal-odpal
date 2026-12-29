import json,sys,collections,re
d=json.load(open(sys.argv[1]));print(collections.Counter(v['type'] for v in d['violations']),'UNCONNECTED',len(d['unconnected_items']))
for v in d['violations']+d['unconnected_items']:
    if 'silk' in v['type'] or v['type'] in('lib_footprint_issues','lib_footprint_mismatch'): continue
    print(v['type'],re.sub(r'.*\(',' (',v['description'])[-70:],'|',' || '.join(f"{a['description'][:48]} @{a['pos']['x']-160:.2f},{a['pos']['y']-100:.2f}" for a in v['items']))

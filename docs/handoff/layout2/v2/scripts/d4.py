import json
o=json.load(open('/tmp/claude-1000/s/355935164456/scratchpad/r3/w/e1.json'))
FT=[(t['net'],t['L'],t['w'],[tuple(t['a']),tuple(t['b'])]) for t in o['tracks'] if t['L']!='In1.Cu']
FV=[(v['net'],v['x'],v['y'],v['d'],v['h']) for v in o['vias']]
FZ=[(z['name'],z['net'],z['L'],z['pr'],.2,.2,'solid',z['out'][0][0]) for z in o['zones'] if not z['rule'] and z['L']!='In1.Cu']
import d3
RULES=d3.RULES;NEAR=d3.NEAR;XL=d3.XL
COST=[c for c in d3.COST if c[5]>=1000]+[(1,-6.95,-.75,-3.65,2.65,1000),(2,-6.95,-.75,-3.65,2.65,1000),(4,-6.95,-.75,-3.65,2.65,1000),
 (7,-50,-.1,-43.4,3.2,1000),(2,-43.4,.3,-29,2.7,5),(7,-24,-2.6,-19.6,0,1.0)]

from lib import *
b=sx(open('/home/ruter/dopał-odpał/reference/seeed-xiao-esp32c5/Seeed Studio ESP32C5.kicad_pcb').read())
print(g1(b,'general'),g1(b,'setup')[:3])
for i in b:
    if isinstance(i,list) and i[0].startswith('gr_') and g1(i,'layer') and g1(i,'layer')[1]=='Edge.Cuts': print(i[0],[g1(i,q) for q in('start','mid','end')])
cx=cy=None
for f in get(b,'footprint'):
    at=g1(f,'at'); ref=[p[2] for p in get(f,'property') if p[1]=='Reference'];val=[p[2] for p in get(f,'property') if p[1]=='Value']
    print(ref,val,f[1],g1(f,'layer')[1],at[1:])

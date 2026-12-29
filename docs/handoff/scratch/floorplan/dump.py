from lib import *
C=netlist();print(len(C))
seen={}
for r,c in sorted(C.items(),key=lambda x:(re.sub(r'\d','',x[0]),int(re.sub(r'\D','',x[0]) or 0))):
    f=seen.setdefault(c['fp'],load(c['fp']))
    P=[p for q in f['cy'].values() for k,pp in q for p in pp]
    b=[min(p[0] for p in P),min(p[1] for p in P),max(p[0] for p in P),max(p[1] for p in P)] if P else None
    print(r,c['v'],c['fp'],'DNP' if c['dnp'] else '',b and [round(z,2) for z in b],{k:len(v) for k,v in f['cy'].items()},' '.join(f"{a}={n}" for a,n in c['nets'].items()) if len(c['nets'])<17 else '')

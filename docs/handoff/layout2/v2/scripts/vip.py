import json,sys,math
o=json.load(open(sys.argv[1]))
def segd(p,a,c):
    dx,dy=c[0]-a[0],c[1]-a[1];l=dx*dx+dy*dy;u=0 if l==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/l));return math.hypot(p[0]-a[0]-u*dx,p[1]-a[1]-u*dy)
def pd(p,q):
    c=False;j=len(q)-1
    for i in range(len(q)):
        if (q[i][1]>p[1])!=(q[j][1]>p[1]) and p[0]<(q[j][0]-q[i][0])*(p[1]-q[i][1])/(q[j][1]-q[i][1])+q[i][0]: c=not c
        j=i
    d=min(segd(p,q[i-1],q[i]) for i in range(len(q)));return -d if c else d
for v in o['vias']:
    for p in o['pads']:
        if p['drill'] or not p['poly'] or not p['L']: continue
        if abs(p['x']-v['x'])>4 or abs(p['y']-v['y'])>4: continue
        d=pd((v['x'],v['y']),p['poly'][0][0]);
        if d<v['h']/2+.05: print(v['net'],round(v['x'],2),round(v['y'],2),v['d'],v['h'],'in/near',p['ref'],p['n'],p['L'][0],'hole-to-pad %.3f'%(d-v['h']/2))

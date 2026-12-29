from a2 import *
b=Bd('w/e2.json');b.rf=[t for t in b.T if t['net'] in RF]
for p in b.P:
    if p['ref']=='U4' and p['drill']: pass
m=0
for v in b.V:
    if v['d']<.5 and not b.vv(v,v['x'],v['y'],.5): v['d']=.5;m+=1
print('.45->.5',m)
vv0=b.vv
def close(v): return [w for w in b.V if w is not v and math.dist((v['x'],v['y']),(w['x'],w['y']))-.3<.2495]
KEEP=[(-37.8,7.1),(-37.3,7.1),(-36.75,7.06),(-28.85,7.06)]
b.vv=lambda v,x,y,d,skip=(),h=.3,edge=.1:vv0(v,x,y,d,skip,h,edge,.25)
k=0
for v in list(b.V):
    if v['net'] in('GND','/power/VBUS') and close(v) and not any(math.dist(q,(v['x'],v['y']))<.06 for q in KEEP):
        r=fix(b,v,.16)
        if r: moveto(b,v,*r);k+=1
b.vv=vv0;print('hh moved',k,'left <.25:',sum(bool(close(v)) for v in b.V))
gz=[z for z in b.Z];n=0
for v in b.V:
    if v['net'] in('GND','+3V3','+5V_PA','+5V_SYS','VIN_PROT') or v['net'].startswith('/power/VB'):
        p=(v['x'],v['y'])
        if -23.3<p[0]<-10 and -4.8<p[1]<6: continue
        if b.vv(v,*p,.62) or rfd(b,*p)<1.0: continue
        if any(z['net']!=v['net'] and pold(p,z['out'][0][0])<.3+.27 for z in b.Z): continue
        if any(q['net']==v['net'] and not q['drill'] and pold(p,q['q'])<.58 for q in b.P if abs(q['x']-p[0])<4 and abs(q['y']-p[1])<4): continue
        if v['net']!='GND' and any(w is not v and w['net']!='GND' and math.dist(p,(w['x'],w['y']))<1.05 for w in b.V): continue
        v['d']=.6;n+=1
print(n,collections.Counter((v['net'] if v['net'] in('GND','+3V3') else 'x',v['d']) for v in b.V))
json.dump(dict(T=[t for t in b.T],V=b.V),open('w/s3.json','w'))

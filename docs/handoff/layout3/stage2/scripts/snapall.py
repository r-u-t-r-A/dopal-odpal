# snapall.py <router out> <out json>: router lines -> exact pad centres, exact 45 deg, merged; adds the fixed copper of des.py
import sys,json,math,des,snap
from collections import defaultdict
LN=['F.Cu','In2.Cu','B.Cu'];SD={'F':['F.Cu'],'B':['B.Cu'],'FB':LN}
nm={p['net'].replace(' ','_'):p['net'] for q in des.I.values() for p in q['pads']}
PC=defaultdict(list)
for r,q in des.I.items():
    for p in q['pads']:
        for l in SD[p['L']]: PC[p['net'],l].append((p['x'],p['y'],r+'.'+p['n']))
fv=defaultdict(list)
for n,x,y,D,h in des.FV: fv[n].append([x,y])
ft=defaultdict(list)
for n,L,w,p in des.FT:
    for a,b in zip(p,p[1:]): ft[n,L].append((a,b))
rv=defaultdict(list);poly=defaultdict(list);cur=None;last=None
for l in open(sys.argv[1]):
    t=l.split();n=nm[t[1]]
    if t[0]=='B': cur=None
    elif t[0]=='T':
        L=LN[int(t[2])];w=float(t[3]);a=(float(t[4]),float(t[5]));b=(float(t[6]),float(t[7]))
        if cur and cur['L']==L and cur['n']==n and math.dist(cur['p'][-1],a)<1e-6: cur['p'].append(b);cur['w']=min(cur['w'],w)
        else: cur=dict(n=n,L=L,w=w,p=[a,b]);poly[n].append(cur)
    else: rv[n].append([float(t[2]),float(t[3]),float(t[4]),float(t[5])])
def inside(p,q):
    r=False
    for (x1,y1),(x2,y2) in zip(q,q[1:]+q[:1]):
        if (y1>p[1])!=(y2>p[1]) and p[0]<(x2-x1)*(p[1]-y1)/(y2-y1)+x1: r=not r
    return r
FT=[];FV=[list(v) for v in des.FV];bad=0
def merge(p):
    q=[p[0]]
    for i in range(1,len(p)-1):
        a,b,c=q[-1],p[i],p[i+1]
        if math.dist(a,b)<1e-6: continue
        if abs((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]))<1e-7: continue
        q.append(b)
    q.append(p[-1]);return q
for n,Q in poly.items():
    V=rv[n]
    def cls(pt,L):
        for x,y,i in PC[n,L]:
            if abs(x-pt[0])<.045 and abs(y-pt[1])<.045: return ('pad',(x,y))
        for v in fv[n]:
            if math.dist(v,pt)<.045: return ('fix',tuple(v))
        for v in V:
            if math.dist(v[:2],pt)<.03: return ('via',v)
        for a,b in ft[n,L]:
            for e in(a,b):
                if math.dist(e,pt)<.045: return ('fix',e)
        return ('T',None)
    for q in Q:
        q['p']=merge(q['p']);q['o']=[tuple(x) for x in q['p']];q['e']=[cls(q['p'][0],q['L']),cls(q['p'][-1],q['L'])]
    for q in Q:   # single straight piece between exact point and a free via: move the via
        if len(q['p'])==2:
            for k in(0,1):
                if q['e'][k][0]in('pad','fix') and q['e'][1-k][0]=='via':
                    v=q['e'][1-k][1];c=q['e'][k][1];a,b=q['p'][k],q['p'][1-k]
                    if abs(a[0]-b[0])<1e-6: v[0]=c[0]
                    elif abs(a[1]-b[1])<1e-6: v[1]=c[1]
                    else: v[0]+=c[0]-a[0];v[1]+=c[1]-a[1]
    done=[]
    for q in sorted(Q,key=lambda q:sum(e[0]=='T' for e in q['e'])):
        p=[list(x) for x in q['p']];fx=[False]*len(p)
        for k,i in((0,0),(1,-1)):
            t,c=q['e'][k]
            if t!='T': p[i]=list(c[:2]);fx[i]=True
        # anchor of a T end: keep its line through the grid point
        r,ok=snap.fix(p,fx)
        for k,i,j in((0,0,1),(1,-1,-2)):
            if q['e'][k][0]!='T': continue
            pt=q['p'][i];best=None
            u=(q['p'][i][0]-q['p'][j][0],q['p'][i][1]-q['p'][j][1]);base=r[j]
            segs=[(a,b,a,b) for a,b in ft[n,q['L']]]+[(d['r'][m],d['r'][m+1],None,None) for d in done if d['L']==q['L'] for m in range(len(d['r'])-1)]
            for a,b,_,_ in segs:
                vx,vy=b[0]-a[0],b[1]-a[1];det=u[0]*vy-u[1]*vx;ln=math.hypot(vx,vy)
                if ln<1e-6: continue
                s=((pt[0]-a[0])*vx+(pt[1]-a[1])*vy)/ln**2;dd=abs((pt[0]-a[0])*vy-(pt[1]-a[1])*vx)/ln
                if s<-.05/ln or s>1+.05/ln or dd>.06: continue
                if abs(det)<1e-6: x=min((a,b),key=lambda e:math.dist(e,pt))
                else: tt=((a[0]-base[0])*vy-(a[1]-base[1])*vx)/det;x=(base[0]+tt*u[0],base[1]+tt*u[1])
                if best is None or math.dist(x,pt)<math.dist(best,pt): best=x
            if best is None and any(z[1]==n and z[2]==q['L'] and inside(pt,z[7]) for z in des.FZ): continue
            if best is None: print('LOOSE T',n,q['L'],pt);bad+=1
            else: r[i]=best
        if not ok: print('NOT EXACT',n,q['L'],[(round(a,3),round(b,3)) for a,b in q['p']],q['e'][0][0],q['e'][1][0]);bad+=1
        q['r']=merge([tuple(x) for x in r]);done.append(q)
    for q in Q: FT.append((n,q['L'],round(q['w'],3),[(round(a,4),round(b,4)) for a,b in q['r']]))
    for v in V: FV.append([n,round(v[0],4),round(v[1],4),v[2],v[3]])
json.dump(dict(FT=[list(t) for t in des.FT]+FT,FV=FV,FZ=des.FZ),open(sys.argv[2],'w'))
print('polylines',len(FT),'vias',len(FV),'problems',bad)

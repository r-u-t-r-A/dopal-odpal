# usage: python3 check.py GEO.json   distance of every text to mask, bodies, other silk, edge; via holes crossed (numpy only)
import json,sys,numpy as np
G=json.load(open(sys.argv[1]));bad=0
def dens(p,st=.03):
    o=[]
    for a,c in zip(p,np.roll(p,-1,0)):
        n=max(1,int(np.hypot(*(c-a))/st));o.append(a+(c-a)*np.arange(n)[:,None]/n)
    return np.vstack(o)
def inside(pts,p):
    r=np.zeros(len(pts),bool)
    for a,c in zip(p,np.roll(p,-1,0)):
        m=(a[1]>pts[:,1])!=(c[1]>pts[:,1])
        if m.any(): r^=m&(pts[:,0]<(c[0]-a[0])*(pts[:,1]-a[1])/((c[1]-a[1]) or 1e-12)+a[0])
    return r
def dist(p,q):          # -1 = overlap, 9 = far
    g=np.maximum(np.maximum(p.min(0)-q.max(0),q.min(0)-p.max(0)),0)
    if np.hypot(*g)>1: return 9
    d=dens(p)
    if inside(d,q).any() or inside(dens(q),p).any(): return -1
    v=np.roll(q,-1,0)-q;L=(v**2).sum(1);L[L==0]=1e-12
    u=np.clip(((d[:,None]-q)*v).sum(2)/L,0,1);w=d[:,None]-(q+u[...,None]*v);return float(np.sqrt((w**2).sum(2)).min())
def corner(x,y):        # distance to the board edge, outline 56 x 17.78 with rounded corners
    X0,Y0,X1,Y1=114.54,91.11,170.54,108.89;r=1 if x<140 else 1.91
    cx=X0+r if x<140 else X1-r;cy=Y0+r if y<100 else Y1-r
    if (x<cx if x<140 else x>cx) and (y<cy if y<100 else y>cy): return r-np.hypot(x-cx,y-cy)
    return min(x-X0,X1-x,y-Y0,Y1-y)
for S,o in G.items():
    A=[np.array(q) for _,q in o['text']];k=0;T=[]
    for s,n in o['groups']: T.append((s,A[k:k+n]));k+=n
    O={c:[(r,np.array(q)) for r,q in o[c]] for c in('mask','body','silk')}
    for i,(s,ps) in enumerate(T):
        m=[]
        for kind,lim in(('mask',.08),('body',.02),('silk',.12)):
            d,r=min((min(dist(p,q) for p in ps),r) for r,q in O[kind]);m.append((kind,r,round(d,2),lim))
        d,r=min((min(dist(p,q) for p in ps for q in q2),r) for j,(r,q2) in enumerate(T) if j!=i);m.append(('text',r,round(d,2),.13))
        m.append(('edge','',round(min(corner(*z) for p in ps for z in p),2),.15))
        v=[]
        for a in o['via']:
            c=np.array([[a[0]+a[2]/2*np.cos(z),a[1]+a[2]/2*np.sin(z)] for z in np.arange(0,6.28,.4)])
            if min(dist(p,c) for p in ps)<0: v.append((round(a[0],2),round(a[1],2)))
        z=np.vstack(ps);f=[x for x in m if x[2]<x[3]];bad+=bool(f)
        print('BAD' if f else 'ok ',S,f'{s:18}',[round(float(t),2) for t in (*z.min(0),*z.max(0))],'VIA '+str(v) if v else '',*[f'{x[0]}:{x[1]}={x[2]}' for x in f])
    for i,(r,p) in enumerate(O['silk']):      # footprint marks: against mask openings and each other
        m=min((dist(p,q),n) for n,q in O['mask']);k=min((dist(p,q),n) for j,(n,q) in enumerate(O['silk']) if j!=i and n!=r)
        if m[0]<.05 or k[0]<.05: print('MARK',S,r,[round(float(t),2) for t in(*p.min(0),*p.max(0))],'mask',m[1],round(m[0],2),'silk',k[1],round(k[0],2))
print('failures',bad)

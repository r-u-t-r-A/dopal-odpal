# placement model: check courtyards / gaps, draw, ratsnest
import json,math,collections,sys,importlib,os
H=os.path.dirname(os.path.abspath(__file__))
G=json.load(open(H+'/w/geo.json'))
def tf(q,pl):
    x,y,a,s=pl;c,n=math.cos(math.radians(a)),math.sin(math.radians(a))
    X,Y=q
    if s=='B': Y=-Y
    return (x+X*c+Y*n,y-X*n+Y*c)
def inst(P):
    out={}
    for r,g in G.items():
        if r not in P: continue
        pl=P[r];b=pl[3]=='B';d=dict(pads=[],cy={})
        for p in g['pads']:
            L=p['L'] if p['L']=='FB' else ('B' if b else 'F')if p['L']=='F' else('F' if b else 'B')
            x,y=tf((p['x'],p['y']),pl);d['pads'].append(dict(n=p['n'],net=p['net'],x=x,y=y,q=[tf(k,pl) for k in p['poly']],L=L,drill=p['drill']))
        for k,l in(('cf','F'),('cb','B')):
            if g[k]: d['cy'][l if not b else 'FB'.replace(l,'')]=[[tf(z,pl) for z in o] for o in g[k]]
        out[r]=d
    return out
def bb(q): return min(a for a,_ in q),min(b for _,b in q),max(a for a,_ in q),max(b for _,b in q)
def ov(p,q):
    A,B=bb(p),bb(q)
    if A[0]>=B[2]-1e-3 or B[0]>=A[2]-1e-3 or A[1]>=B[3]-1e-3 or B[1]>=A[3]-1e-3: return 0
    from matplotlib.path import Path
    import numpy as np
    x0,y0,x1,y1=max(A[0],B[0]),max(A[1],B[1]),min(A[2],B[2]),min(A[3],B[3])
    g=np.stack(np.meshgrid(np.linspace(x0+.002,x1-.002,25),np.linspace(y0+.002,y1-.002,25)),-1).reshape(-1,2)
    return min(x1-x0,y1-y0) if (Path(p).contains_points(g)&Path(q).contains_points(g)).any() else 0
def check(P,xl,land=None,quiet=0):
    I=inst(P);R=sorted(I);bad=[]
    for i,r in enumerate(R):
        for s,o in I[r]['cy'].items():
            for t in R[i+1:]:
                if s in I[t]['cy']:
                    m=max(ov(p,q) for p in o for q in I[t]['cy'][s])
                    if m>0 and {r,t}!={'J2','J3'}: bad.append((round(m,2),s,r,t))
        for p in I[r]['pads']:
            b=bb(p['q'])
            if r!='J2' and (b[0]<xl+.3 or b[1]<-8.59 or b[3]>8.59 or b[2]>10.24): bad.append(('edge',r,p['n']))
            if land and 'B' in p['L'] and r!='U8':
                a=land;dx=max(a[0]-b[2],b[0]-a[2],0);dy=max(a[1]-b[3],b[1]-a[3],0)
                if math.hypot(dx,dy)<(.6 if p['net']!='GND' else .25): bad.append(('land',r,p['n'],round(math.hypot(dx,dy),2)))
    gap=[]
    for i,r in enumerate(R):
        for t in R[i+1:]:
            if math.dist(P[r][:2],P[t][:2])>14: continue
            m=9
            for p in I[r]['pads']:
                for q in I[t]['pads']:
                    if set(p['L'])&set(q['L']):
                        a,b=bb(p['q']),bb(q['q']);m=min(m,math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0)))
            if m<.349: gap.append((round(m,2),r,t))
    if not quiet: print('courtyard/edge/land:',*sorted(bad,key=str),sep='\n  ');print('pad gaps <.35:',*sorted(gap),sep=' ')
    return bad,gap
def rats(P,skip=('GND',)):
    I=inst(P);N=collections.defaultdict(list)
    for r,d in I.items():
        for p in d['pads']:
            if p['net'] and p['net'] not in skip and not p['net'].startswith('unc'): N[p['net']].append((p['x'],p['y'],r+'.'+p['n']))
    E=[]
    for n,v in N.items():
        T=[v[0]];U=v[1:]
        while U:
            d,a,b=min(((math.dist(a[:2],b[:2]),a,b) for a in T for b in U),key=lambda q:q[0]);E.append((n,a,b));T.append(b);U.remove(b)
    return E
def col(n):
    import hashlib,colorsys
    if n=='GND': return(.55,.62,.55)
    if n in('+3V3','+5V_PA','+5V_SYS'): return {'+3V3':(.8,.3,.9),'+5V_PA':(.9,.3,.5),'+5V_SYS':(.5,.3,.9)}[n]
    if not n or n.startswith('unc'): return(.8,.8,.8)
    h=int(hashlib.md5(n.encode()).hexdigest(),16);return colorsys.hsv_to_rgb((h%997)/997,.6,.9)
def draw(P,side,box,fn,scale=60,xl=None,land=None,rat=True,lab='net'):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon,Circle,Rectangle
    x0,y0,x1,y1=box;fig,ax=plt.subplots(figsize=((x1-x0)*scale/100,(y1-y0)*scale/100),dpi=100);fig.subplots_adjust(.02,.03,.995,.995)
    I=inst(P)
    if land and side=='B': ax.add_patch(Rectangle((land[0],land[1]),land[2]-land[0],land[3]-land[1],fc=(1,.9,.5),ec='orange'))
    for r,d in I.items():
        for o in d['cy'].get(side,[]): ax.add_patch(Polygon(o,fc='none',ec='m',lw=.6))
        for p in d['pads']:
            if side in p['L']:
                ax.add_patch(Polygon(p['q'],fc=col(p['net']),ec='k',lw=.4))
                if lab and not(r in('U4','U8','U5') and p['drill']): ax.text(p['x'],p['y'],p['n']+'\n'+p['net'].split('/')[-1][:9],fontsize=scale/17,ha='center',va='center',clip_on=True)
            if p['drill']: ax.add_patch(Circle((p['x'],p['y']),p['drill']/2,fc='w',ec='k',lw=.3))
        if side in d['cy'] and (P[r][3]==side or r=='J3'):
            c=bb([z for o in d['cy'][side] for z in o]);ax.text((c[0]+c[2])/2,(c[1]+c[3])/2,r,fontsize=scale/8,ha='center',va='center',color='b',weight='bold',clip_on=True)
    if rat:
        for n,a,b in rats(P):
            ax.plot([a[0],b[0]],[a[1],b[1]],color=col(n),lw=.9,alpha=.9)
    if xl is not None: ax.plot([xl,10.541,10.541,xl,xl],[-8.89,-8.89,8.89,8.89,-8.89],'k',lw=1.5)
    ax.axvline(-10.414,color='c',lw=.8,ls='--')
    ax.set_xlim(x0,x1);ax.set_ylim(y1,y0);ax.set_xticks(range(math.ceil(x0),int(x1)+1));ax.set_yticks(range(math.ceil(y0),int(y1)+1));ax.grid(alpha=.25);ax.tick_params(labelsize=7);fig.savefig(fn);plt.close(fig)
V4={r:tuple(g['v4']) for r,g in G.items()}
if __name__=='__main__':
    print(len(G));L=(-43.8,-4.5,-29.45,7.75);check(V4,-53.46,L);draw(V4,'F',(-54,-9,11,9),'w/v4F.png',30,-53.46);draw(V4,'B',(-54,-9,11,9),'w/v4B.png',30,-53.46,L)
    e=json.load(open('w/v4.json'));I=inst(V4);m=0
    for p in e['pads']:
        if p['ref'] not in('D3','D7'): m=max(m,min((math.dist((p['x'],p['y']),(q['x'],q['y'])) for q in I[p['ref']]['pads'] if q['n']==p['n']),default=0))
    print('max model error',m)

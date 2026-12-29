import pcbnew,sys,json,math
import numpy as np
from pcbnew import *
sys.path.insert(0,'/tmp/claude-1000/s/355935164456/scratchpad/v3-4qZv/silk')
import spec
src,dst=sys.argv[1:3];b=LoadBoard(src);mm=ToMM
V=lambda x,y:VECTOR2I(FromMM(float(x)),FromMM(float(y)))
def polys(ps):
    return [np.array([[mm(o.CPoint(k).x),mm(o.CPoint(k).y)] for k in range(o.PointCount())]) for o in (ps.Outline(i) for i in range(ps.OutlineCount()))]
def P(it,L):
    s=SHAPE_POLY_SET();it.TransformShapeToPolygon(s,L,0,2000,ERROR_OUTSIDE);return polys(s)
def box(p): return p.min(0),p.max(0)
def dens(p,st=.02):
    q=np.roll(p,-1,0);o=[]
    for a,c in zip(p,q):
        n=max(1,int(np.hypot(*(c-a))/st));o.append(a+(c-a)*np.arange(n)[:,None]/n)
    return np.vstack(o)
def inside(pts,p):
    q=np.roll(p,-1,0);r=np.zeros(len(pts),bool)
    for a,c in zip(p,q):
        m=(a[1]>pts[:,1])!=(c[1]>pts[:,1])
        if m.any(): r^=m&(pts[:,0]<(c[0]-a[0])*(pts[:,1]-a[1])/((c[1]-a[1]) or 1e-12)+a[0])
    return r
def dist(p,q,cut=1.0):   # polygon to polygon; <=0 overlap
    a,A=box(p);c,C=box(q);g=np.maximum(np.maximum(a-C,c-A),0)
    if np.hypot(*g)>cut:return cut
    d=dens(p)
    if inside(d,q).any() or inside(dens(q),p).any(): return -1
    s=q;e=np.roll(q,-1,0);v=e-s;L=(v**2).sum(1);L[L==0]=1e-12
    u=np.clip(((d[:,None]-s)*v).sum(2)/L,0,1);w=d[:,None]-(s+u[...,None]*v)
    return float(np.sqrt((w**2).sum(2)).min())
sides={'F':(F_Mask,F_Fab,F_SilkS,F_Cu),'B':(B_Mask,B_Fab,B_SilkS,B_Cu)}
changed=[]
def fpg(ref,uuid):
    for g in b.FindFootprintByReference(ref).GraphicalItems():
        if g.m_Uuid.AsString()==uuid: return g
    raise KeyError(uuid)
def desc(g):
    d={'layer':g.GetLayerName(),'uuid':g.m_Uuid.AsString()}
    if g.GetClass()=='PCB_TEXT': d.update(kind='text',text=g.GetText(),x=mm(g.GetPosition().x),y=mm(g.GetPosition().y),size=mm(g.GetTextHeight()),thickness=mm(g.GetTextThickness()))
    elif g.GetShape()==SHAPE_T_CIRCLE: d.update(kind='circle',center=[mm(g.GetStart().x),mm(g.GetStart().y)],radius=mm(g.GetRadius()),width=mm(g.GetWidth()))
    else: d.update(kind='segment',start=[mm(g.GetStart().x),mm(g.GetStart().y)],end=[mm(g.GetEnd().x),mm(g.GetEnd().y)],width=mm(g.GetWidth()))
    return d
import fix
fix.F.sort(key=lambda z:z[2]=='delete')
items={z[1]:fpg(z[0],z[1]) for z in fix.F};olds={k:desc(g) for k,g in items.items()}
for ref,uuid,act,args,why in fix.F:
    g=items[uuid];old=olds[uuid]
    if act=='delete': b.FindFootprintByReference(ref).Remove(g);new=None
    elif act=='seg': g.SetStart(V(*args[:2]));g.SetEnd(V(*args[2:4]));new=desc(g)
    elif act=='circle':
        g.SetStart(V(*args[:2]));g.SetEnd(V(args[0]+args[2],args[1]));g.SetWidth(FromMM(args[3]));new=desc(g)
    elif act=='poly':
        ps=g.GetPolyShape().Outline(0);q=np.array([[mm(ps.CPoint(k).x),mm(ps.CPoint(k).y)] for k in range(ps.PointCount())]);c=q.mean(0);q=c+(q-c)*args[0]+np.array(args[1:3])
        old.update(kind='polygon',points=[[mm(ps.CPoint(k).x),mm(ps.CPoint(k).y)] for k in range(ps.PointCount())])
        n=SHAPE_POLY_SET();n.NewOutline();[n.Append(V(*z)) for z in q];g.SetPolyShape(n);new=dict(layer=g.GetLayerName(),kind='polygon',points=q.round(4).tolist(),width=mm(g.GetWidth()))
    elif act=='text':
        g.SetPosition(V(*args[:2]));g.SetTextSize(V(args[2],args[2]));g.SetTextThickness(FromMM(args[3]));new=desc(g)
    changed.append(dict(ref=ref,action='delete' if act=='delete' else 'modify',reason=why,old=old,new=new))
# obstacles
ob={}
for s,(mk,fab,sk,cu) in sides.items():
    o=[]
    for f in b.GetFootprints():
        r=f.GetReference();bb=None
        for p in f.Pads():
            if p.IsOnLayer(mk): o+=[('mask',r+'.'+p.GetNumber(),q,.15) for q in P(p,mk)]
            elif p.GetAttribute()==PAD_ATTRIB_NPTH: o+=[('hole',r,q,.15) for q in P(p,cu)]
        for g in f.GraphicalItems():
            if g.GetClass()=='PCB_SHAPE' and g.GetLayer()==fab:
                x=g.GetBoundingBox();q=[x.GetLeft(),x.GetTop(),x.GetRight(),x.GetBottom()];bb=q if bb is None else [min(bb[0],q[0]),min(bb[1],q[1]),max(bb[2],q[2]),max(bb[3],q[3])]
            if g.GetLayer()==sk: o+=[('silk',r,q,.15) for q in P(g,sk)]
        for t in f.GetFields():
            if t.IsVisible() and t.GetLayer()==sk: print('VISIBLE FIELD',r,t.GetName())
        if bb and r!='J3':
            x0,y0,x1,y1=[mm(v) for v in bb];x0+=.05;y0+=.05;x1-=.05;y1-=.05
            o.append(('body',r,np.array([[x0,y0],[x1,y0],[x1,y1],[x0,y1]]),.03))
    for d in b.GetDrawings():
        if d.GetLayer()==mk: o+=[('mask','HEATSINK',q,.15) for q in P(d,mk)]
    ob[s]=o
vias=[(mm(t.GetPosition().x),mm(t.GetPosition().y),mm(t.GetDrill())) for t in b.GetTracks() if t.GetClass()=='PCB_VIA']+[(mm(p.GetPosition().x),mm(p.GetPosition().y),mm(p.GetDrillSizeX())) for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSizeX() and not p.IsOnLayer(B_Mask)]
edge=np.vstack([dens(q) for d in b.GetDrawings() if d.GetLayer()==Edge_Cuts for q in P(d,Edge_Cuts)])
def edged(p): 
    d=dens(p);return float(np.sqrt(((d[:,None]-edge[None])**2).sum(2)).min())
placed=[];bad=0;texts=[]
J={'L':GR_TEXT_H_ALIGN_LEFT,'C':GR_TEXT_H_ALIGN_CENTER,'R':GR_TEXT_H_ALIGN_RIGHT}
for s in spec.T:
    sk=sides[s['side']][2];t=PCB_TEXT(b);t.SetText(s['text']);t.SetLayer(sk);t.SetTextSize(V(s['w'],s['h']));t.SetTextThickness(FromMM(s['th']))
    t.SetHorizJustify(J[s['just']]);t.SetVertJustify(GR_TEXT_V_ALIGN_CENTER);t.SetTextAngleDegrees(s['rot']);t.SetMirrored(s['side']=='B');t.SetPosition(V(s['x'],s['y']))
    b.Add(t);texts.append((s,P(t,sk)))
lines=[]
for l in spec.LINES:
    g=PCB_SHAPE(b,SHAPE_T_SEGMENT);g.SetLayer(sides[l[0]][2]);g.SetStart(V(l[1],l[2]));g.SetEnd(V(l[3],l[4]));g.SetWidth(FromMM(l[5]));b.Add(g)
    texts.append((dict(id='line%s'%(l[1:3],),text='LINE',side=l[0]),P(g,sides[l[0]][2])))
rep=[]
for i,(s,ps) in enumerate(texts):
    a=np.vstack(ps);lo,hi=a.min(0),a.max(0);best={}
    def upd(k,n,d,lim):
        if k not in best or d<best[k][1]: best[k]=(n,round(d,3),lim)
    for k,n,q,lim in ob[s['side']]: upd(k,n,min(dist(p,q) for p in ps),lim)
    for j,(s2,p2) in enumerate(texts):
        if j!=i and s2['side']==s['side']: upd('text',s2['id'],min(dist(p,q) for p in ps for q in p2),.15 if 'line' not in (s['id']+s2['id']) else .1)
    upd('edge','edge',min(edged(p) for p in ps),.15)
    nv=sum(1 for v in vias if any(dist(p,np.array([[v[0]+v[2]/2*math.cos(z),v[1]+v[2]/2*math.sin(z)] for z in np.arange(0,6.28,.5)]))<0 for p in ps if abs(v[0]-(lo+hi)[0]/2)<9))
    f=[f'{k}:{v[0]}={v[1]}' for k,v in best.items() if v[1]<v[2]-.001]
    bad+=bool(f);rep.append(dict(id=s['id'],text=s['text'],side=s['side'],bbox=[round(float(v),2) for v in (*lo,*hi)],best={k:v[:2] for k,v in best.items()},via_holes_under=nv,fail=f))
    print('BAD' if f else 'ok ',s['side'],s['id'],s['text'],rep[-1]['bbox'],'vias',nv,f, 'min',min(((v[1],k,v[0]) for k,v in best.items() if k!='body')))
print('failures',bad)
b.Save(dst) if hasattr(b,'Save') else SaveBoard(dst,b)
json.dump(dict(rep=rep,changed=changed),open('/tmp/claude-1000/s/355935164456/scratchpad/v3-4qZv/silk/report.json','w'),indent=1)
if len(sys.argv)>3:  # existing polarity/pin1 marks near mask
    for s in 'FB':
        for k,n,q,_ in ob[s]:
            if k=='silk':
                m=min(((dist(q,o[2]),o[1]) for o in ob[s] if o[0]=='mask'));e=edged(q)
                if m[0]<.149 or e<.15 : print('EXIST',s,n,[round(float(v),2) for v in (*q.min(0),*q.max(0))],round(m[0],3),m[1],'edge',round(e,2))

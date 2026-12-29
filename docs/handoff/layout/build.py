import pcbnew,sys,math,json,shutil,os
sys.path.insert(0,'/tmp/claude-1000/s/355935164456/scratchpad/layout')
from design import *
LD='/tmp/claude-1000/s/355935164456/scratchpad/layout';SRC='/home/ruter/dopał-odpał/dopal-odpal-pcb'
for e in('kicad_pro','kicad_dru'): shutil.copy(f'{SRC}/dopal-odpal-pcb.{e}',f'{LD}/w/w.{e}')
b=pcbnew.LoadBoard(f'{SRC}/dopal-odpal-pcb.kicad_pcb')
mm=lambda v:int(round(v*1e6));pt=lambda x,y:pcbnew.VECTOR2I(mm(x+160),mm(y+100))
n=b.GetNetsByName();moves=[]
fresh='--live' not in sys.argv
if fresh:
    for r,(dx,dy,dr) in MOVES.items():
        f=b.FindFootprintByReference(r);p=f.GetPosition();f.SetPosition(pcbnew.VECTOR2I(p.x+mm(dx),p.y+mm(dy)))
        if dr: f.SetOrientationDegrees(f.GetOrientationDegrees()+dr)
    for r,(x,y,_) in ABS.items():
        f=b.FindFootprintByReference(r);f.SetPosition(pt(x,y))
        for a in(0,180):
            f.SetOrientationDegrees(a)
            if f.FindPadByNumber('2').GetPosition().x<f.FindPadByNumber('1').GetPosition().x: break
    for r in list(MOVES)+list(ABS):
        f=b.FindFootprintByReference(r);moves.append(dict(reference=r,x=f.GetPosition().x/1e6,y=f.GetPosition().y/1e6,rotation=f.GetOrientationDegrees()%360))
    json.dump(moves,open(LD+'/moves.json','w'))
    for name,(x0,y0,x1,y1) in RULE:
        zz=pcbnew.ZONE(b);zz.SetIsRuleArea(True);zz.SetDoNotAllowZoneFills(True);zz.SetDoNotAllowTracks(True);zz.SetDoNotAllowVias(True);zz.SetDoNotAllowPads(False);zz.SetDoNotAllowFootprints(False)
        zz.SetLayerSet(pcbnew.LSET.AllCuMask(4));zz.SetZoneName(name);zz.Outline().NewOutline()
        for x,y in rect(x0,y0,x1,y1): zz.Outline().Append(pt(x,y))
        b.Add(zz)
    for nm,net,L,pr,clr,mw,conn,pts in Z:
        zz=pcbnew.ZONE(b);zz.SetLayer(b.GetLayerID(L));zz.SetNet(n[net]);zz.SetAssignedPriority(pr);zz.SetLocalClearance(mm(clr));zz.SetMinThickness(mm(mw))
        zz.SetPadConnection({'solid':pcbnew.ZONE_CONNECTION_FULL,'thermal_pth':pcbnew.ZONE_CONNECTION_THT_THERMAL}[conn]);zz.SetThermalReliefGap(mm(.25));zz.SetThermalReliefSpokeWidth(mm(.4));zz.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS);zz.SetZoneName(nm);zz.Outline().NewOutline()
        for x,y in pts: zz.Outline().Append(pt(x,y))
        b.Add(zz)
def poly(ps): return ps
# ---- auto GND vias
obs=[] # (kind,layer or None,geom,clear)
def segd(p,a,c):
    dx,dy=c[0]-a[0],c[1]-a[1];l=dx*dx+dy*dy;u=0 if l==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/l));return math.hypot(p[0]-a[0]-u*dx,p[1]-a[1]-u*dy)
def inpoly(p,q):
    c=False;j=len(q)-1
    for i in range(len(q)):
        if (q[i][1]>p[1])!=(q[j][1]>p[1]) and p[0]<(q[j][0]-q[i][0])*(p[1]-q[i][1])/(q[j][1]-q[i][1])+q[i][0]: c=not c
        j=i
    return c
def pd(p,q):
    if inpoly(p,q): return 0
    return min(segd(p,q[i-1],q[i]) for i in range(len(q)))
pads=[]
for f in b.GetFootprints():
    for p in f.Pads():
        for L in(pcbnew.F_Cu,pcbnew.B_Cu):
            if p.IsOnLayer(L):
                s=pcbnew.SHAPE_POLY_SET();p.TransformShapeToPolygon(s,L,0,5000,pcbnew.ERROR_INSIDE)
                for i in range(s.OutlineCount()): pads.append((p.GetNetname(),[(s.Outline(i).CPoint(j).x/1e6-160,s.Outline(i).CPoint(j).y/1e6-100) for j in range(s.Outline(i).PointCount())],p.GetDrillSizeX()>0))
PB=[(min(a for a,_ in q)-.6,min(b for _,b in q)-.6,max(a for a,_ in q)+.6,max(b for _,b in q)+.6) for _,q,_ in pads]
TB=[(min(a for a,_ in p)-.8,min(b for _,b in p)-.8,max(a for a,_ in p)+.8,max(b for _,b in p)+.8) for _,_,_,p in T]
import functools
RFN=('RF_C5',R+'RF_M1',R+'RF_M2',R+'RF_PAD',R+'PA_IN',R+'PA_OUT',R+'RF_A',R+'RF_ANT')
holes=[(x,y,h) for _,x,y,d,h in VI]
def ok(x,y,d,h,zin2=True,res=True,sp=0,auto=[]):
    r=d/2
    if not(-39.16+r<=x<=10.24-r and -8.59+r<=y<=8.59-r): return False
    if -38.95-r-.1<x<-36.9+r+.1 and .7-r-.1<y<2.5+r+.1: return False
    for a,c in auto:
        if math.hypot(x-a,y-c)<sp: return False
    for net,vx,vy,vd,vh in VI:
        g=math.hypot(x-vx,y-vy)
        if net!='GND' and g<r+vd/2+.2 or g<h/2+vh/2+.25: return False
    return static(round(x,4),round(y,4),d,h,zin2,res)
@functools.lru_cache(None)
def static(x,y,d,h,zin2,res):
    r=d/2
    for (net,q,th),bx in zip(pads,PB):
        if not(bx[0]<x<bx[2] and bx[1]<y<bx[3]): continue
        dd=pd((x,y),q)
        if dd<(r+.2 if net!='GND' or th else h/2+.12): return False
        if net=='GND' and dd<=0: return False
    for (net,L,w,p),bx in zip(T,TB):
        if net=='GND' or not(bx[0]<x<bx[2] and bx[1]<y<bx[3]): continue
        c=.22 if net in RFN else .16
        if any(segd((x,y),p[i],p[i+1])<r+w/2+c for i in range(len(p)-1)): return False
    for nm,net,L,pr,clr,mw,conn,q in Z:
        if net=='GND' or (L=='In2.Cu' and not zin2): continue
        if pd((x,y),q)<r+.2: return False
    if res:
        for q in RES:
            if any(segd((x,y),q[i],q[i+1])<r+.23 for i in range(len(q)-1)): return False
    return True
C=(-23.2,1.6);ring=[(x,y) for n_,x,y,d,h in VI if n_=='GND' and 2.8<=math.dist((x,y),(-23.2,1.6))<=5.5];st=[]
# RF stitching first
for net in RFN:
    for nn,L,w,p in T:
        if nn!=net: continue
        for i in range(len(p)-1):
            l=math.dist(p[i],p[i+1]);k=0
            while k<=l+1e-6:
                x=p[i][0]+(p[i+1][0]-p[i][0])*k/l;y=p[i][1]+(p[i+1][1]-p[i][1])*k/l
                for s in(-1,1):
                    for off in(.62,.7,.8,.9,1.0,1.15,1.3):
                        if ok(x,y+s*off,.5,.25,True,False,.9,st):
                            if math.dist((x,y+s*off),C)<5.5: 
                                if not ok(x,y+s*off,.5,.3,True,False,.9,st): continue
                            st.append((x,y+s*off));break
                k+=.1
for x,y in st:
    rr=math.dist((x,y),C);h=.3 if 2.8<=rr<=5.5 else .25;VI.append(('GND',round(x,3),round(y,3),.5,h));ring+=[(x,y)] if h==.3 else []
for sp in(1.0,.8,.65,.58):
    j=0
    ys=[C[1]-5.5+.1*k for k in range(111)]
    for y in ys:
        for k in range(111):
            x=C[0]-5.5+.1*k;rr=math.dist((x,y),C)
            if 2.8<=rr<=5.5 and ok(x,y,.5,.3,True,True,sp,ring): ring.append((x,y));VI.append(('GND',round(x,3),round(y,3),.5,.3))
print('ring',len(ring),'rf stitch',len(st))
# one GND via near each front/back GND pad lacking one, then coarse stitching
GT=[]
def cover(q,maxd):
    return any(v[0]=='GND' and pd((v[1],v[2]),q)<maxd for v in VI)
nov=[]
for net,q,th in pads:
    if net!='GND' or th: continue
    cx=sum(a for a,_ in q)/len(q);cy=sum(a for _,a in q)/len(q)
    if inpoly((cx,cy),rect(-24.6,.2,-21.8,3.0)) or inpoly((cx,cy),rect(-5.4,-2.4,-.6,2.4)): continue
    if cover(q,.42): continue
    best=None
    for zi in(True,False):
      for d,h in((.5,.25),(.45,.2)):
        for i in range(-16,17):
            for k in range(-16,17):
                x=cx+i*.1;y=cy+k*.1;dd=pd((x,y),q)
                if dd<.7 and (best is None or dd<best[0]) and ok(x,y,d,h,zi,True): best=(dd,x,y,d,h)
        if best: break
      if best: break
    if best: VI.append(('GND',round(best[1],3),round(best[2],3),best[3],best[4]))
    else: nov.append((round(cx,2),round(cy,2)))
print('GND pads with no near via',nov)
json.dump(dict(T=T,VI=VI),open(LD+'/copper.json','w'))
for net,L,w,p in T:
    for i in range(len(p)-1):
        s=pcbnew.PCB_TRACK(b);s.SetNet(n[net]);s.SetLayer(b.GetLayerID(L));s.SetWidth(mm(w));s.SetStart(pt(*p[i]));s.SetEnd(pt(*p[i+1]));b.Add(s)
for net,x,y,d,h in VI:
    s=pcbnew.PCB_VIA(b);s.SetNet(n[net]);s.SetPosition(pt(x,y));s.SetWidth(mm(d));s.SetDrill(mm(h));b.Add(s)
if '--nofill' not in sys.argv: pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(LD+'/w/w.kicad_pcb')

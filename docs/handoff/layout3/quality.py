import sys,math,collections
from pcbnew import *
b=LoadBoard(sys.argv[1]);mm=ToMM
pads=[(f.GetReference(),p) for f in b.GetFootprints() for p in f.Pads()]
tr=[t for t in b.GetTracks() if t.Type()!=PCB_VIA_T];vi=[t for t in b.GetTracks() if t.Type()==PCB_VIA_T]
ends=collections.defaultdict(list)
for t in tr:
    for a,o in((t.GetStart(),t.GetEnd()),(t.GetEnd(),t.GetStart())): ends[(a.x,a.y,t.GetLayer())].append((t,o))
off=[];cent=0
for r,p in pads:
    for (x,y,l),v in ends.items():
        if not p.IsOnLayer(l) or not p.HitTest(VECTOR2I(x,y)): continue
        for t,o in v:
            if p.HitTest(o): continue
            if t.GetNetname()!=p.GetNetname(): continue
            c=p.GetPosition();d=VECTOR2I(x-c.x,y-c.y);a=-p.GetOrientation().AsRadians()
            lx=abs(d.x*math.cos(a)+d.y*math.sin(a));ly=abs(-d.x*math.sin(a)+d.y*math.cos(a))
            fx,fy=lx/(p.GetSize().x/2),ly/(p.GetSize().y/2)
            if math.hypot(d.x,d.y)<20000: cent+=1
            else: off.append((r+'.'+p.GetNumber(),p.GetNetname(),round(mm(int(lx)),2),round(mm(int(ly)),2),round(max(fx,fy),2),b.GetLayerName(l),round(mm(x),2),round(mm(y),2)))
print('pad entries centred',cent,'off-centre',len(off)); 
print('near pad edge (>70%):',sum(o[4]>.7 for o in off)); print(sorted(off,key=lambda o:-o[4])[:25])
ang=collections.Counter();odd=[]
for t in tr:
    dx,dy=t.GetEnd().x-t.GetStart().x,t.GetEnd().y-t.GetStart().y;a=math.degrees(math.atan2(dy,dx))%45
    k=min(a,45-a);ang['45/90' if k<.5 else 'odd']+=1
    if k>=.5: odd.append((t.GetNetname(),round(mm(t.GetStart().x),2),round(mm(t.GetStart().y),2),round(k,1),round(mm(int(t.GetLength())),2)))
print('angles',ang,odd[:15]); print('tracks',len(tr),'shorter than 0.2mm',sum(t.GetLength()<200000 for t in tr))
bend=collections.Counter();bl=[]
for (x,y,l),v in ends.items():
    if len(v)==2 and v[0][0].GetNetname()==v[1][0].GetNetname():
        u=[(o.x-x,o.y-y) for _,o in v];c=(u[0][0]*u[1][0]+u[0][1]*u[1][1])/(math.hypot(*u[0])*math.hypot(*u[1])+1e-9);g=round(math.degrees(math.acos(max(-1,min(1,c)))))
        if any(p.IsOnLayer(l) and p.HitTest(VECTOR2I(x,y)) for _,p in pads) or any(w.GetPosition()==VECTOR2I(x,y) for w in vi): continue
        bend['<90' if g<89 else '90' if g<91 else 'ok']+=1
        if g<91: bl.append((v[0][0].GetNetname(),round(mm(x),2),round(mm(y),2),g))
print('bends',bend,bl[:20])
print('width changes',sum(1 for v in ends.values() if len(v)==2 and v[0][0].GetWidth()!=v[1][0].GetWidth()))

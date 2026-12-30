import pcbnew,json
from shapely.geometry import box,Polygon,Point
from shapely.ops import unary_union
b=pcbnew.LoadBoard('/tmp/claude-1000/s/355935164456/scratchpad/r5/w/final.kicad_pcb');L=box(-35.6,-4.78,-21.2,7.47);mm=pcbnew.ToMM;R=[]
for f in b.GetFootprints():
    if not f.IsFlipped(): continue
    g=[]
    for d in f.GraphicalItems():
        if d.GetLayer()==pcbnew.B_Fab and hasattr(d,'GetStart') and d.GetClass()!='PCB_TEXT':
            q=d.GetBoundingBox();w=mm(d.GetWidth())/2;g.append(box(mm(q.GetLeft())-160+w,mm(q.GetTop())-100+w,mm(q.GetRight())-160-w,mm(q.GetBottom())-100-w))
    for p in f.Pads(): q=p.GetBoundingBox();g.append(box(mm(q.GetLeft())-160,mm(q.GetTop())-100,mm(q.GetRight())-160,mm(q.GetBottom())-100))
    h=unary_union(g).envelope;R.append((round(h.distance(L),2),f.GetReference(),f.GetFPIDAsString().split(':')[-1][:28],[round(v,2) for v in h.bounds]))
for r in sorted(R)[:16]: print(r)
n={b_:[] for b_ in()}
hs=[]
for t in b.GetTracks():
    if t.Type()==pcbnew.PCB_VIA_T: hs.append((mm(t.GetPosition().x)-160,mm(t.GetPosition().y)-100,.15,t.GetNetname()))
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetDrillSizeX(): continue
        for l in(pcbnew.F_Cu,pcbnew.B_Cu):
            if p.IsOnLayer(l):
                q=p.GetEffectivePolygon(l).Outline(0);P=Polygon([(mm(q.CPoint(i).x)-160,mm(q.CPoint(i).y)-100) for i in range(q.PointCount())])
                for x,y,r,nn in hs:
                    d=P.distance(Point(x,y))-r
                    if d<.0999 and f.GetReference() not in('U8','U4'): print('hole near pad',f.GetReference(),p.GetNumber(),nn,round(x,2),round(y,2),round(d,3))
for i,a in enumerate(hs):
    for c in hs[i+1:]:
        d=((a[0]-c[0])**2+(a[1]-c[1])**2)**.5
        if d<.499: print('vias close',a,c,round(d,3))

for t in b.GetTracks():
    n=t.GetNetname()
    if n=='GND': continue
    S=(mm(t.GetStart().x)-160,mm(t.GetStart().y)-100);E=(mm(t.GetEnd().x)-160,mm(t.GetEnd().y)-100)
    from shapely.geometry import LineString
    if t.Type()==pcbnew.PCB_VIA_T: d=Point(S).distance(L)-mm(t.GetWidth(pcbnew.B_Cu))/2
    elif t.GetLayer()==pcbnew.B_Cu: d=LineString([S,E]).distance(L)-mm(t.GetWidth())/2
    else: continue
    if d<.599: print('LIVE near land',n,S,E,round(d,3))

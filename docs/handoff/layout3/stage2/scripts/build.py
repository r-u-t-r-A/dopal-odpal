# build.py <v4.kicad_pcb> <placement json> <out.kicad_pcb>: placement-only board from v4
# json: {"XL":tail edge x, "LAND":[x0,y0,x1,y1], "DX":tail shift from v4, "U4X":x, "P":{ref:[x,y,rot,side]}}
import pcbnew,json,sys
KEEP=[]
src,js,out=sys.argv[1:4];b=pcbnew.LoadBoard(src);o=json.load(open(js));P=o['P'];mm=lambda v:int(round(v*1e6));V=lambda x,y:pcbnew.VECTOR2I(mm(160+x),mm(100+y))
XL,DX,X,LAND=o['XL'],o['DX'],o['U4X'],o['LAND']
for t in list(b.GetTracks()): (KEEP.append(t),b.Remove(t))
for f in list(b.GetFootprints()):
    r=f.GetReference()
    if r not in P: print('removed',r);(KEEP.append(f),b.Remove(f));continue
    x,y,a,s=P[r]
    if f.IsFlipped()!=(s=='B'): f.Flip(f.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(a);f.SetPosition(V(x,y))
    f.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_INHERITED)
    for p in f.Pads():
        p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL if r in('U4','U8') and p.GetDrillSizeX() else pcbnew.ZONE_CONNECTION_INHERITED)
for d in list(b.GetDrawings()):
    L=d.GetLayerName()
    if L=='Edge.Cuts':
        for g,s in((d.GetStart,d.SetStart),(d.GetEnd,d.SetEnd)):
            pass
        if d.GetStart().x/1e6-160<-40 and d.GetEnd().x/1e6-160<-40: d.Move(pcbnew.VECTOR2I(mm(DX),0))
        elif d.GetStart().x/1e6-160<-40: d.SetStart(pcbnew.VECTOR2I(d.GetStart().x+mm(DX),d.GetStart().y))
        elif d.GetEnd().x/1e6-160<-40: d.SetEnd(pcbnew.VECTOR2I(d.GetEnd().x+mm(DX),d.GetEnd().y))
    elif L in('B.Mask','F.Silkscreen','B.Silkscreen'): (KEEP.append(d),b.Remove(d))
def rect(q,x0,y0,x1,y1):
    c=pcbnew.SHAPE_LINE_CHAIN()
    for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1)): c.Append(V(x,y))
    c.SetClosed(True);s=pcbnew.SHAPE_POLY_SET();s.AddOutline(c);s.thisown=0;return s
m=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_POLY);m.SetLayer(pcbnew.B_Mask);m.SetPolyShape(rect(0,*LAND));m.SetFilled(True);m.SetWidth(0);b.Add(m)
for z in list(b.Zones()):
    n=z.GetZoneName()
    if n.startswith('GND_'): z.SetOutline(rect(0,XL+.3,-8.59,10.24,8.59));z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    elif n=='U4_FANOUT': z.SetOutline(rect(0,X-7.9,-4.0,X+5.2,5.7))
    elif n=='FLASH_FANOUT': z.SetOutline(rect(0,X-.2,-6.1,X+4.1,-3.4))
    elif z.GetIsRuleArea(): z.Move(pcbnew.VECTOR2I(mm(DX),0))
    else: (KEEP.append(z),b.Remove(z))

# copper
nets=b.GetNetsByName();LID={n:b.GetLayerID(n) for n in('F.Cu','In1.Cu','In2.Cu','B.Cu')}
CU=json.load(open(sys.argv[4])) if len(sys.argv)>4 else dict(FT=[],FV=[],FZ=[])
def seg(net,L,w,a,b2):
    t=pcbnew.PCB_TRACK(b);t.SetStart(V(*a));t.SetEnd(V(*b2));t.SetWidth(mm(w));t.SetLayer(LID[L]);t.SetNet(nets[net]);b.Add(t);KEEP.append(t)
for net,L,w,p in CU['FT']:
    for q in range(len(p)-1): seg(net,L,w,p[q],p[q+1])
for net,x,y,D,h in CU['FV']:
    t=pcbnew.PCB_VIA(b);t.SetPosition(V(x,y));t.SetWidth(mm(D));t.SetDrill(mm(h));t.SetNet(nets[net]);b.Add(t);KEEP.append(t)
for name,net,L,pr,cl,mw,con,pts in CU['FZ']:
    z=pcbnew.ZONE(b);c=pcbnew.SHAPE_LINE_CHAIN()
    for x,y in pts: c.Append(V(x,y))
    c.SetClosed(True);s=pcbnew.SHAPE_POLY_SET();s.AddOutline(c);s.thisown=0
    z.SetOutline(s);z.SetLayer(LID[L]);z.SetNet(nets[net]);z.SetZoneName(name);z.SetAssignedPriority(pr);z.SetLocalClearance(mm(cl));z.SetMinThickness(mm(mw));z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL);z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS);b.Add(z);KEEP.append(z)
print("fill",flush=True);pcbnew.ZONE_FILLER(b).Fill(b.Zones());b.Save(out)
print('parts',len(b.GetFootprints()),'zones',[(z.GetZoneName(),z.GetPadConnection()) for z in b.Zones() if not z.GetIsRuleArea()])
bb=b.GetBoardEdgesBoundingBox();print('size',bb.GetWidth()/1e6,bb.GetHeight()/1e6)

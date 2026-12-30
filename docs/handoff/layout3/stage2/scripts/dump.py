import pcbnew,json,sys
b=pcbnew.LoadBoard(sys.argv[1]);o={'pads':[],'tracks':[],'vias':[],'zones':[],'crt':[]}
def poly(ps): return [[[ (ps.Outline(i).CPoint(j).x/1e6-160,ps.Outline(i).CPoint(j).y/1e6-100) for j in range(ps.Outline(i).PointCount())]]+[[(ps.Hole(i,h).CPoint(j).x/1e6-160,ps.Hole(i,h).CPoint(j).y/1e6-100) for j in range(ps.Hole(i,h).PointCount())] for h in range(ps.HoleCount(i))] for i in range(ps.OutlineCount())]
for f in b.GetFootprints():
    for p in f.Pads():
        L=[b.GetLayerName(l) for l in p.GetLayerSet().CuStack()] if hasattr(p.GetLayerSet(),'CuStack') else [n for n in('F.Cu','In1.Cu','In2.Cu','B.Cu') if p.IsOnLayer(b.GetLayerID(n))]
        ps=pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps,p.GetLayerSet().CuStack()[0] if L else pcbnew.F_Mask,0,5000,pcbnew.ERROR_INSIDE)
        o['pads'].append(dict(ref=f.GetReference(),n=p.GetNumber(),net=p.GetNetname(),L=L,x=p.GetPosition().x/1e6-160,y=p.GetPosition().y/1e6-100,poly=poly(ps),drill=p.GetDrillSizeX()/1e6))
    for side in('F','B'):
        c=f.GetCourtyard(pcbnew.F_CrtYd if side=='F' else pcbnew.B_CrtYd)
        if c.OutlineCount(): o['crt'].append(dict(ref=f.GetReference(),s=side,poly=poly(c)))
for t in b.GetTracks():
    if t.Type()==pcbnew.PCB_VIA_T: o['vias'].append(dict(net=t.GetNetname(),x=t.GetPosition().x/1e6-160,y=t.GetPosition().y/1e6-100,d=t.GetWidth(pcbnew.F_Cu)/1e6,h=t.GetDrillValue()/1e6))
    else: o['tracks'].append(dict(net=t.GetNetname(),L=t.GetLayerName(),a=(t.GetStart().x/1e6-160,t.GetStart().y/1e6-100),b=(t.GetEnd().x/1e6-160,t.GetEnd().y/1e6-100),w=t.GetWidth()/1e6))
for z in b.Zones():
    for l in z.GetLayerSet().CuStack():
        o['zones'].append(dict(name=z.GetZoneName(),net=z.GetNetname(),L=b.GetLayerName(l),rule=z.GetIsRuleArea(),pr=z.GetAssignedPriority(),out=poly(z.Outline()),fill=[] if z.GetIsRuleArea() else poly(z.GetFilledPolysList(l))))
json.dump(o,open(sys.argv[2],'w'))
print(len(o['pads']),len(o['tracks']),len(o['vias']),len(o['zones']))

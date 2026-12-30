import pcbnew,json,sys
b=pcbnew.LoadBoard('/tmp/claude-1000/s/355935164456/scratchpad/r5/w/v4.kicad_pcb');O={}
def P(ps): return [[(ps.Outline(i).CPoint(j).x/1e6,ps.Outline(i).CPoint(j).y/1e6) for j in range(ps.Outline(i).PointCount())] for i in range(ps.OutlineCount())]
for f in b.GetFootprints():
    r=f.GetReference();x,y,a,s=f.GetPosition().x/1e6-160,f.GetPosition().y/1e6-100,f.GetOrientationDegrees(),f.IsFlipped()
    if r in('D3','D7'): continue
    f.SetPosition(pcbnew.VECTOR2I(0,0))
    if s: f.Flip(pcbnew.VECTOR2I(0,0),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(0);d=dict(v4=(round(x,4),round(y,4),a,'B' if s else 'F'),pads=[],val=f.GetValue(),fp=f.GetFPIDAsString())
    for p in f.Pads():
        ps=pcbnew.SHAPE_POLY_SET();fr=p.IsOnLayer(pcbnew.F_Cu);bk=p.IsOnLayer(pcbnew.B_Cu)
        if not(fr or bk): continue
        p.TransformShapeToPolygon(ps,pcbnew.F_Cu if fr else pcbnew.B_Cu,0,5000,pcbnew.ERROR_INSIDE)
        d['pads'].append(dict(n=p.GetNumber(),net=p.GetNetname(),x=p.GetPosition().x/1e6,y=p.GetPosition().y/1e6,poly=P(ps)[0],L='FB' if fr and bk else 'F' if fr else 'B',drill=p.GetDrillSizeX()/1e6))
    d['cf']=P(f.GetCourtyard(pcbnew.F_CrtYd));d['cb']=P(f.GetCourtyard(pcbnew.B_CrtYd));O[r]=d
json.dump(O,open('/tmp/claude-1000/s/355935164456/scratchpad/r5/w/geo.json','w'))

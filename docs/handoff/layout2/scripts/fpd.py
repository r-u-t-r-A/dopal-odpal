import pcbnew,json,sys
b=pcbnew.LoadBoard(sys.argv[1]);o={}
for f in b.GetFootprints():
    p=f.GetPosition();cy=f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd).BBox()
    g=[round(v/1e6,3) for v in(cy.GetX(),cy.GetY(),cy.GetRight(),cy.GetBottom())]
    o[f.GetReference()]=dict(x=round(p.x/1e6-160,4),y=round(p.y/1e6-100,4),r=f.GetOrientationDegrees()%360,s='B' if f.IsFlipped() else 'F',c=[round(g[0]-160,2),round(g[1]-100,2),round(g[2]-160,2),round(g[3]-100,2)],fp=f.GetFPIDAsString().split(':')[-1],v=f.GetValue(),lock=f.IsLocked())
json.dump(o,open(sys.argv[2],'w'))
for z in b.Zones(): print(z.GetZoneName(),z.GetNetname(),z.GetLayerSet().FmtHex() if hasattr(z.GetLayerSet(),'FmtHex') else '',z.GetAssignedPriority(),z.GetIsRuleArea())
for d in b.GetDrawings():
    if d.GetLayerName()=='Edge.Cuts': print(d.GetShapeStr(),d.GetStart()/1e6 if 0 else (d.GetStart().x/1e6,d.GetStart().y/1e6),(d.GetEnd().x/1e6,d.GetEnd().y/1e6))
    else: print(d.GetLayerName(),d.GetClass(), d.GetText() if hasattr(d,'GetText') else '', (d.GetPosition().x/1e6,d.GetPosition().y/1e6))

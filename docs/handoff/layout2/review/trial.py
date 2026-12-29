import pcbnew
D='/tmp/claude-1000/s/355935164456/scratchpad/lrev/trial/dopal-odpal-pcb.kicad_pcb'
b=pcbnew.LoadBoard(D); mm=pcbnew.FromMM; V=lambda x,y:pcbnew.VECTOR2I(mm(160+x),mm(100+y))
n=lambda s:b.FindNet(s)
def dele(x,y,net):
    c=0
    for t in list(b.GetTracks()):
        if t.Type()==pcbnew.PCB_VIA_T and t.GetNetname()==net and (t.GetPosition()-V(x,y)).EuclideanNorm()<mm(.03): b.Delete(t); c+=1
    print('del',x,y,net,c)
def via(x,y,net,d=.5,h=.25):
    v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(mm(d)); v.SetDrill(mm(h)); v.SetNet(n(net)); b.Add(v)
dele(-31.0,3.12,'GND')
for x in(-34.13,-30.7):
    for y in(6.9,7.45,8.0): dele(x,y,'+5V_PA')
for x in(-38.3,-37.7,-37.1,-36.5,-35.9): via(x,8.3,'+5V_PA')
via(-33.89,4.93,'GND',.45,.2); via(-17.2,5.31,'GND',.45,.2); via(-30.7,8.3,'+5V_PA'); via(-34.13,8.3,'+5V_PA')
via(-22.81,-.50,'GND',.45,.2); via(-9.47,3.6,'GND',.45,.2)
for z in b.Zones():
    if z.GetZoneName()=='5V_IN2':
        o=z.Outline()
        for i in range(o.TotalVertices()):
            p=o.CVertex(i)
            if abs(p.x-mm(160-38.0))<10: o.SetVertex(i,pcbnew.VECTOR2I(mm(160-38.65),p.y))
def rect(l,x0,y0,x1,y1):
    s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_POLY); s.SetLayer(l); s.SetFilled(True); s.SetWidth(0)
    c=pcbnew.SHAPE_LINE_CHAIN(); [c.Append(V(*p)) for p in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; c.SetClosed(True)
    s.SetPolyShape(pcbnew.SHAPE_POLY_SET(c)); b.Add(s)
for d in list(b.GetDrawings()):
    if d.GetLayer()==pcbnew.B_Mask: b.Delete(d)
# land without slit: island 0.95 mm square round the DET via
for r in((-43.95,-4.9,-29.45,-1.03),(-43.95,-1.03,-38.05,-.13),(-37.15,-1.03,-29.45,-.13),(-43.95,-.13,-29.45,7.75),(-29.45,.5,-25.1,7.75)): rect(pcbnew.B_Mask,*r)
def ko(x0,y0,x1,y1,name):
    z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetZoneName(name); z.SetLayer(pcbnew.In1_Cu)
    z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    c=pcbnew.SHAPE_LINE_CHAIN(); [c.Append(V(*p)) for p in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; c.SetClosed(True); z.AddPolygon(c); b.Add(z)
ko(-45.0,.7,-43.95,2.5,'FL1_1'); ko(-48.25,.7,-47.2,2.5,'FL1_3'); ko(-49.9,1.1,-48.8,2.1,'J6_1')
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(D)

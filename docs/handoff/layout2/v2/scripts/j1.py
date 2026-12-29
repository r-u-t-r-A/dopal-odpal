import pcbnew
LD='/tmp/claude-1000/s/355935164456/scratchpad/r3/w/';mm=1e6
b=pcbnew.LoadBoard(LD+'final.kicad_pcb');P=lambda x,y:pcbnew.VECTOR2I(int((x+160)*mm),int((y+100)*mm))
s=pcbnew.SHAPE_POLY_SET()
for z in b.Zones():
    if z.GetZoneName()=='GND_F': s.Append(pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(pcbnew.F_Cu)))
vs=[(t.GetPosition(),t.GetWidth(pcbnew.F_Cu)/2) for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T and t.GetNetname()=='GND']
c=lambda x,y:s.Contains(P(x,y)) or any((P(x,y)-p).EuclideanNorm()<r for p,r in vs)
def run(f,a,z):
    o=[];st=None;u=a
    while u<=z+.005:
        h=f(u)
        if h and st is None: st=u
        if not h and st is not None: o.append((round(st,2),round(u-st,2)));st=None
        u+=.01
    if st is not None:o.append((round(st,2),round(u-st,2)))
    return o
x0,x1,y0,y1=-42.1,-39.6,4.2,8.2
for g in(.05,.15,.25): print(g,'left',run(lambda y:c(x0-g,y),y0,y1),'right',run(lambda y:c(x1+g,y),y0,y1),'top',run(lambda x:c(x,y0-g),x0,x1),'bottom',run(lambda x:c(x,y1+g),x0,x1))
print([ (p.GetNumber(),p.GetLocalZoneConnection(),p.GetLocalThermalSpokeWidthOverride(),p.GetLocalThermalGapOverride()) for p in b.FindFootprintByReference('J1').Pads()])

import pcbnew
LD='/tmp/claude-1000/s/355935164456/scratchpad/r3/w/'
b=pcbnew.LoadBoard(LD+'e1.kicad_pcb');mm=lambda v:int(round(v*1e6));V=lambda x,y:pcbnew.VECTOR2I(mm(160+x),mm(100+y))
LN=['F.Cu','In2.Cu','B.Cu']
for l in open(LD+'best_d4.txt'):
    q=l.split();f=list(map(float,q[2:]))
    if q[0]=='T':
        t=pcbnew.PCB_TRACK(b);t.SetNet(b.FindNet(q[1]));t.SetLayer(b.GetLayerID(LN[int(f[0])]));t.SetWidth(mm(f[1]));t.SetStart(V(f[2],f[3]));t.SetEnd(V(f[4],f[5]));b.Add(t)
    else:
        t=pcbnew.PCB_VIA(b);t.SetNet(b.FindNet(q[1]));t.SetPosition(V(f[0],f[1]));t.SetWidth(mm(f[2]));t.SetDrill(mm(f[3]));b.Add(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones());b.Save(LD+'final.kicad_pcb')

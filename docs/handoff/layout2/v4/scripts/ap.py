# apply w/<in>.json (tracks+vias) to v3 -> w/<out>.kicad_pcb ; optional router file
import pcbnew,json,sys,os
LD='/tmp/claude-1000/s/355935164456/scratchpad/r4/w/'
src,out=sys.argv[1:3];b=pcbnew.LoadBoard(LD+'v3.kicad_pcb');o=json.load(open(LD+src+'.json'));mm=lambda v:int(round(v*1e6));V=lambda x,y:pcbnew.VECTOR2I(mm(160+x),mm(100+y));X=lambda p:(round(p.x/1e6-160,4),round(p.y/1e6-100,4))
LN=['F.Cu','In2.Cu','B.Cu'];R=lambda q:(round(q[0],4),round(q[1],4))
T=[(t['net'],t['L'],round(t['w'],4),*sorted([R(t['a']),R(t['b'])])) for t in o['T']];W=[(v['net'],round(v['x'],4),round(v['y'],4),v['d'],v['h']) for v in o['V']]
if len(sys.argv)>3:
    for l in open(LD+sys.argv[3]):
        q=l.split();f=list(map(float,q[2:]))
        if q[0]=='T': T.append((q[1],LN[int(f[0])],f[1],*sorted([R(f[2:4]),R(f[4:6])])))
        else: W.append((q[1],f[0],f[1],.45 if -19.3<=f[0]<=-10.6 and -4.4<=f[1]<=4.6 else .5,.3))
T=set(t for t in T if t[3]!=t[4]);W=set(W)
for t in list(b.GetTracks()):
    if t.Type()==pcbnew.PCB_VIA_T: k=(t.GetNetname(),*X(t.GetPosition()));m=[w for w in W if w[:3]==k];S=W
    else: k=(t.GetNetname(),t.GetLayerName(),round(t.GetWidth()/1e6,4),*sorted([X(t.GetStart()),X(t.GetEnd())]));m=[k] if k in T else [];S=T
    if m:
        S.discard(m[0])
        if S is W: t.SetWidth(mm(m[0][3]));t.SetDrill(mm(m[0][4]))
    else: b.Delete(t)
for n,L,w,a,c in T:
    t=pcbnew.PCB_TRACK(b);t.SetNet(b.FindNet(n));t.SetLayer(b.GetLayerID(L));t.SetWidth(mm(w));t.SetStart(V(*a));t.SetEnd(V(*c));b.Add(t)
for n,x,y,d,h in W:
    t=pcbnew.PCB_VIA(b);t.SetNet(b.FindNet(n));t.SetPosition(V(x,y));t.SetWidth(mm(d));t.SetDrill(mm(h));b.Add(t)
for p in b.FindFootprintByReference('U4').Pads():
    if p.GetNumber()=='49' and p.GetDrillSizeX(): p.SetSize(pcbnew.VECTOR2I(mm(.45),mm(.45)));p.SetDrillSize(pcbnew.VECTOR2I(mm(.3),mm(.3)))
f=b.FindFootprintByReference('R7');q=f.GetPosition();f.SetPosition(pcbnew.VECTOR2I(q.x,q.y-mm(.15)))
f=b.FindFootprintByReference('R18');q=f.GetPosition();f.SetPosition(pcbnew.VECTOR2I(q.x-mm(.05),q.y-mm(.05)))
if os.path.exists(LD+'extra.py'): exec(open(LD+'extra.py').read())
b.GetDesignSettings().m_ViasMinAnnularWidth=mm(.075)
pcbnew.ZONE_FILLER(b).Fill(b.Zones());b.Save(LD+out+'.kicad_pcb')

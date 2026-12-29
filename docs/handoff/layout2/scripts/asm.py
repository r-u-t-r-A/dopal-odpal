import pcbnew,json,sys
LD='/tmp/claude-1000/s/355935164456/scratchpad/r2';sys.path.insert(0,LD);import importlib
m,src,rt,out=sys.argv[1:5];d=importlib.import_module(m)
b=pcbnew.LoadBoard(src);n=b.GetNetsByName();mm=lambda v:int(round(v*1e6));pt=lambda x,y:pcbnew.VECTOR2I(mm(x+160),mm(y+100))
LN=['F.Cu','In2.Cu','B.Cu'];T=[(a,L,w,p[i],p[i+1]) for a,L,w,p in d.FT for i in range(len(p)-1)];Vv=list(d.FV)
for l in open(rt):
    q=l.split()
    if q[0]=='T': T.append((q[1],LN[int(q[2])],float(q[3]),(float(q[4]),float(q[5])),(float(q[6]),float(q[7]))))
    else: Vv.append((q[1],float(q[2]),float(q[3]),float(q[4]),float(q[5])))
N={k.replace(' ','_'):v for k,v in ((str(k),v) for k,v in n.items())}
for a,L,w,p,q in T:
    s=pcbnew.PCB_TRACK(b);s.SetNet(N[a]);s.SetLayer(b.GetLayerID(L));s.SetWidth(mm(w));s.SetStart(pt(*p));s.SetEnd(pt(*q));b.Add(s)
for a,x,y,D,h in Vv:
    s=pcbnew.PCB_VIA(b);s.SetNet(N[a]);s.SetPosition(pt(x,y));s.SetWidth(mm(D));s.SetDrill(mm(h));b.Add(s)
def area(name,r,ban):
    zz=pcbnew.ZONE(b);zz.SetIsRuleArea(True);zz.SetDoNotAllowZoneFills(ban);zz.SetDoNotAllowTracks(ban);zz.SetDoNotAllowVias(ban);zz.SetDoNotAllowPads(False);zz.SetDoNotAllowFootprints(False)
    zz.SetLayerSet(pcbnew.LSET.AllCuMask(4));zz.SetZoneName(name);zz.Outline().NewOutline();x0,y0,x1,y1=r
    for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1)): zz.Outline().Append(pt(x,y))
    b.Add(zz)
for name,r in d.RULES: area(name,r,True)
for name,r in getattr(d,'AREAS',[('U4_FANOUT',(-9.3,-4.4,-.6,4.6))]): area(name,r,False)
for nm,net,L,pr,clr,mw,conn,pts in d.FZ:
    zz=pcbnew.ZONE(b);zz.SetLayer(b.GetLayerID(L));zz.SetNet(N[net]);zz.SetAssignedPriority(pr);zz.SetLocalClearance(mm(clr));zz.SetMinThickness(mm(mw))
    zz.SetPadConnection({'solid':pcbnew.ZONE_CONNECTION_FULL,'thermal_pth':pcbnew.ZONE_CONNECTION_THT_THERMAL}[conn]);zz.SetThermalReliefGap(mm(.25));zz.SetThermalReliefSpokeWidth(mm(.4));zz.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS);zz.SetZoneName(nm);zz.Outline().NewOutline()
    for x,y in pts: zz.Outline().Append(pt(x,y))
    b.Add(zz)
for pts in getattr(d,'MASK',[]):
    q=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_POLY);q.SetLayer(b.GetLayerID('B.Mask'));q.SetFilled(True);q.SetWidth(0);q.SetPolyPoints([pt(*k) for k in pts]);b.Add(q)
pcbnew.ZONE_FILLER(b).Fill(b.Zones());b.Save(out);print('T',len(T),'V',len(Vv))

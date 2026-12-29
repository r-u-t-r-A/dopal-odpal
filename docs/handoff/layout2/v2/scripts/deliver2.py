import pcbnew,json,collections,sys
sys.path.insert(0,'/tmp/claude-1000/s/355935164456/scratchpad/r3');import d3
D='/tmp/claude-1000/s/355935164456/scratchpad/r3/w/v2/';b=pcbnew.LoadBoard('/tmp/claude-1000/s/355935164456/scratchpad/r3/w/final.kicad_pcb');m=lambda v:round(v/1e6,4);P=lambda p:[m(p.x),m(p.y)]
w=lambda n,o:open(D+n,'w').write(json.dumps(o,indent=1))
fs=sorted(b.GetFootprints(),key=lambda f:f.GetReference())
w('placements.json',[dict(ref=f.GetReference(),x=m(f.GetPosition().x),y=m(f.GetPosition().y),rotation=f.GetOrientationDegrees(),side='B' if f.IsFlipped() else 'F',footprint=f.GetFPIDAsString()) for f in fs])
R={n:r for n,r in d3.RULES+d3.AREAS};Z=[]
for z in b.Zones():
    o=z.Outline().COutline(0);e=dict(name=z.GetZoneName(),layers=[b.GetLayerName(l) for l in z.GetLayerSet().Seq()],points=[P(o.CPoint(i)) for i in range(o.PointCount())])
    if z.GetIsRuleArea(): e.update(rule_area=True,no_tracks=z.GetDoNotAllowTracks(),no_vias=z.GetDoNotAllowVias(),no_copper=z.GetDoNotAllowZoneFills(),no_pads=z.GetDoNotAllowPads(),no_footprints=z.GetDoNotAllowFootprints())
    else: e.update(rule_area=False,net=z.GetNetname(),priority=z.GetAssignedPriority(),clearance=m(z.GetLocalClearance()),min_width=m(z.GetMinThickness()),pad_connection={pcbnew.ZONE_CONNECTION_FULL:'solid',pcbnew.ZONE_CONNECTION_THT_THERMAL:'thermal for through-hole pads, solid for SMD'}[z.GetPadConnection()],thermal_gap=m(z.GetThermalReliefGap()),thermal_spoke=m(z.GetThermalReliefSpokeWidth()),islands='always remove')
    Z.append(e)
w('zones.json',Z)
CN={pcbnew.ZONE_CONNECTION_FULL:'solid',pcbnew.ZONE_CONNECTION_THERMAL:'thermal'}
G=lambda v:None if v is None else m(v)
w('pad_overrides.json',{'note':'pad-level zone connection; null = use the zone value (gap 0.25)','pads':[dict(ref=f.GetReference(),pad=p.GetNumber(),net=p.GetNetname(),connection=CN.get(p.GetLocalZoneConnection(),str(p.GetLocalZoneConnection())),spoke_width=G(p.GetLocalThermalSpokeWidthOverride()),gap=G(p.GetLocalThermalGapOverride())) for f in fs for p in f.Pads() if p.GetLocalZoneConnection() in CN]})
c=collections.defaultdict(lambda:[0,0,0.]);T=[];V=[]
for t in b.GetTracks():
    q=c[t.GetNetname()]
    if t.Type()==pcbnew.PCB_VIA_T: q[1]+=1;V.append(dict(net=t.GetNetname(),at=P(t.GetPosition()),diameter=m(t.GetWidth(pcbnew.F_Cu)),drill=m(t.GetDrillValue())))
    else: q[0]+=1;q[2]+=m(t.GetLength());T.append(dict(net=t.GetNetname(),layer=b.GetLayerName(t.GetLayer()),width=m(t.GetWidth()),start=P(t.GetStart()),end=P(t.GetEnd())))
w('copper_counts.json',{'total':{'tracks':len(T),'vias':len(V)},'nets':{k:dict(tracks=v[0],vias=v[1],length_mm=round(v[2],2)) for k,v in sorted(c.items())}})
w('copper.json',{'tracks':T,'vias':V})
E=[];M=[]
for d in b.GetDrawings():
    if d.GetLayerName()=='Edge.Cuts':
        e=dict(shape=d.GetShapeStr(),start=P(d.GetStart()),end=P(d.GetEnd()),width=m(d.GetWidth()))
        if d.GetShape()==pcbnew.SHAPE_T_ARC: e.update(mid=P(d.GetArcMid()),center=P(d.GetCenter()))
        E.append(e)
    if d.GetLayerName()=='B.Mask': o=d.GetPolyShape().COutline(0);M.append([P(o.CPoint(i)) for i in range(o.PointCount())])
w('outline.json',{'size_mm':[64.0,17.78],'note':'board coordinates; plan = board - (160,100)','edge_cuts':E,'back_mask_openings':M})
print(len(fs),len(Z),len(T),len(V),len(E),len(M),collections.Counter((v['diameter'],v['drill']) for v in V),min(e['start'][0] for e in E),max(e['start'][0] for e in E))
print({n for n in c if any(t['net']==n and t['width']<.12 for t in T)}, min(t['width'] for t in T))
print('0.4 vias',[(v['net'],v['at']) for v in V if v['diameter']==.4 and not(140.7<=v['at'][0]<=149.4 and 95.6<=v['at'][1]<=104.6)])

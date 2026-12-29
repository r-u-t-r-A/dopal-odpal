import pcbnew
LD='/tmp/claude-1000/s/355935164456/scratchpad/r4/w/';mm=1e6;R={}
for n in('v3','e3'):
    b=pcbnew.LoadBoard(LD+n+'.kicad_pcb');S=[]
    for d in list(b.GetDrawings())+[x for f in b.GetFootprints() for x in list(f.GraphicalItems())+list(f.GetFields())]:
        if d.GetLayerName() not in('F.Silkscreen','B.Silkscreen') or (hasattr(d,'IsVisible') and not d.IsVisible()): continue
        ps=pcbnew.SHAPE_POLY_SET()
        d.TransformShapeToPolygon(ps,d.GetLayer(),0,5000,pcbnew.ERROR_INSIDE)
        nm=d.GetText() if hasattr(d,'GetText') else 'graphic of '+(d.GetParentFootprint().GetReference() if d.GetParentFootprint() else 'board')
        S.append((nm.replace('\n','/'),d.GetLayerName()[0],ps,d))
    r=set();h=set();pd=set()
    for t in b.GetTracks():
        if t.Type()!=pcbnew.PCB_VIA_T: continue
        for nm,l,ps,d in S:
            c=(nm,l,round(d.GetPosition().x/mm-160,1),round(d.GetPosition().y/mm-100,1))
            if ps.Collide(t.GetPosition(),t.GetDrillValue()//2): h.add(c)
            elif ps.Collide(t.GetPosition(),t.GetWidth(pcbnew.F_Cu)//2): r.add(c)
    for f in b.GetFootprints():
        for p in f.Pads():
            for nm,l,ps,d in S:
                if p.IsOnLayer(pcbnew.F_Mask if l=='F' else pcbnew.B_Mask) and ps.Collide(p.GetEffectiveShape(pcbnew.F_Cu if l=='F' else pcbnew.B_Cu),0): pd.add((nm,l,f.GetReference()))
    R[n]=(h,r-h,pd)
for i,k in enumerate(('hole','ring only','pad opening')): print(k,'v3',len(R['v3'][i]),'now',len(R['e3'][i]),'NEW:',sorted(R['e3'][i]-R['v3'][i]))

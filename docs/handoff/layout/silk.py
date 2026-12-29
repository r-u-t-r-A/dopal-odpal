import pcbnew,sys,collections
b=pcbnew.LoadBoard(sys.argv[1]);bad=[];lay=collections.Counter()
for f in b.GetFootprints():
    for fld in f.GetFields():
        n=fld.GetName();L=fld.GetLayerName()
        if n in('Reference','Value'): lay[(n,L,fld.IsVisible())]+=1
        if 'Silk' in L and (n in('Reference','Value') or fld.IsVisible()): bad.append((f.GetReference(),n,L))
    for g in f.GraphicalItems():
        if g.GetClass()=='PCB_TEXT' and 'Silk' in g.GetLayerName(): bad.append((f.GetReference(),'TEXT',g.GetText()))
print(lay);print('silk texts',bad)
u=b.FindFootprintByReference('U8');print(collections.Counter(p.GetDrillSizeX()/1e6 for p in u.Pads()), u.GetLayerName())

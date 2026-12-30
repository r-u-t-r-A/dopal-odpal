# proof: smallest plated hole on the delivered board
import pcbnew,sys,collections
b=pcbnew.LoadBoard(sys.argv[1]);C=collections.Counter()
for t in b.GetTracks():
    if t.Type()==pcbnew.PCB_VIA_T: C['via',t.GetWidth(pcbnew.F_Cu)/1e6,t.GetDrillValue()/1e6]+=1
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetDrillSizeX(): C['pad '+f.GetReference(),'plated' if p.GetAttribute()!=pcbnew.PAD_ATTRIB_NPTH else 'NPTH',p.GetSize().x/1e6,min(p.GetDrillSizeX(),p.GetDrillSizeY())/1e6]+=1
for k,v in sorted(C.items(),key=str): print(k,v)
print('smallest plated hole',min(k[-1] for k in C if 'NPTH' not in k))

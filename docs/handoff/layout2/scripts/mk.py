import pcbnew,json,sys,os
sys.path.insert(0,sys.argv[1]);import importlib
pl=importlib.import_module(sys.argv[2]);LD='/tmp/claude-1000/s/355935164456/scratchpad/r2'
SH=getattr(pl,'SH',-2.0);OL=getattr(pl,'OL',SH)
b=pcbnew.LoadBoard(LD+'/proj/dopal-odpal-pcb.kicad_pcb')
for t in list(b.GetTracks()): b.Delete(t)
for z in list(b.Zones()): b.Delete(z)
mm=lambda v:int(round(v*1e6))
for d in list(b.GetDrawings()):
    if d.GetLayerName()=='Edge.Cuts':
        def f(p): return pcbnew.VECTOR2I(p.x+mm(OL),p.y) if p.x<mm(125) else p
        if d.GetShape()==pcbnew.SHAPE_T_ARC: 
            if d.GetStart().x<mm(125): d.Move(pcbnew.VECTOR2I(mm(OL),0))
        else: s,e=f(d.GetStart()),f(d.GetEnd());d.SetStart(s);d.SetEnd(e)
import glob
def lib(n):
    for base in ('/app/share/kicad/footprints','/usr/share/kicad/footprints','/app/extensions/Library/Footprints','/app/extensions/Library/Footprints/footprints'):
        if os.path.isdir(f'{base}/{n}.pretty'): return f'{base}/{n}.pretty'
    g=glob.glob(f'/app/**/{n}.pretty',recursive=True);return g[0]
for ref,k in getattr(pl,'R4',{}).items():
    f=b.FindFootprintByReference(ref);nm=('Capacitor_SMD','C_0402_1005Metric') if k=='C' else ('Inductor_SMD','L_0402_1005Metric')
    g=pcbnew.FootprintLoad(lib(nm[0]),nm[1]);g.SetFPID(pcbnew.LIB_ID(*nm));g.SetParent(b);g.SetPosition(f.GetPosition());g.SetReference(ref);g.SetValue(f.GetValue());g.SetPath(f.GetPath());g.SetAttributes(f.GetAttributes())
    for fl in f.GetFields():
        if fl.GetName() not in('Reference','Value','Footprint') and not g.HasField(fl.GetName()): (g.SetField(fl.GetName(),fl.GetText()),[k.SetVisible(False) or k.SetLayer(pcbnew.F_Fab) for k in g.GetFields() if k.GetName()==fl.GetName()])
    g.Reference().SetLayer(f.Reference().GetLayer());g.Value().SetLayer(f.Value().GetLayer());g.Reference().SetVisible(f.Reference().IsVisible());g.Value().SetVisible(f.Value().IsVisible())
    for p in [q for q in f.Pads() if q.GetNumber()]: g.FindPadByNumber(p.GetNumber()).SetNet(p.GetNet())
    b.Delete(f);b.Add(g)
for f in b.GetFootprints():
    r=f.GetReference();f.SetLocked(False)
    if r in pl.STAY: continue
    p=f.GetPosition()
    if r not in pl.NEW: f.SetPosition(pcbnew.VECTOR2I(p.x+mm(SH),p.y));continue
    x,y,a,s=pl.NEW[r]
    if (s=='B')!=f.IsFlipped(): f.Flip(f.GetPosition(),pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(a);f.SetPosition(pcbnew.VECTOR2I(mm(x+160),mm(y+100)))
b.Save(sys.argv[3])
